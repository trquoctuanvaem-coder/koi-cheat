import CryptoKit
import Foundation

struct KoiFileEntry: Codable, Hashable {
    let path: String
    let mode: String        // "replace" | "add"
    let size: UInt64
    let sha256: String
}

struct KoiManifest: Codable {
    let formatVersion: Int
    let id: String
    let name: String
    let version: String
    let author: String
    let note: String
    let createdAt: String
    let files: [KoiFileEntry]
}

enum KoiPackageError: LocalizedError {
    case truncated
    case badMagic
    case unsupportedVersion(Int)
    case badManifest
    case badPath(String)
    case checksumMismatch(String)

    var errorDescription: String? {
        switch self {
        case .truncated: return "Gói .koi bị cắt cụt"
        case .badMagic: return "Không phải gói .koi (sai magic KOIPKG1)"
        case .unsupportedVersion(let v): return "Phiên bản định dạng .koi không hỗ trợ: \(v)"
        case .badManifest: return "Manifest JSON không hợp lệ"
        case .badPath(let p): return "Đường dẫn không hợp lệ: \(p)"
        case .checksumMismatch(let p): return "Sai sha256: \(p)"
        }
    }
}

/// Đọc gói payload .koi (spec: docs/ARCHITECTURE.md mục 3).
struct KoiPackage {
    let url: URL
    let manifest: KoiManifest
    let blobs: [Data]

    static let magic = Data("KOIPKG1\u{0}".utf8)

    init(url: URL, manifest: KoiManifest, blobs: [Data]) {
        self.url = url
        self.manifest = manifest
        self.blobs = blobs
    }

    init(url: URL) throws {
        let data = try Data(contentsOf: url)
        self = try KoiPackage.decode(data: data, url: url)
    }

    var totalBytes: UInt64 {
        manifest.files.reduce(0) { $0 + $1.size }
    }

    static func decode(data: Data, url: URL) throws -> KoiPackage {
        let bytes = [UInt8](data)
        guard bytes.count >= 16 else { throw KoiPackageError.truncated }
        guard Data(bytes[0..<8]) == magic else { throw KoiPackageError.badMagic }
        let version = readU32(bytes, 8)
        guard version == 1 else { throw KoiPackageError.unsupportedVersion(Int(version)) }
        let manifestLength = Int(readU32(bytes, 12))
        guard manifestLength >= 0, 16 + manifestLength <= bytes.count else { throw KoiPackageError.truncated }

        let manifestData = Data(bytes[16..<(16 + manifestLength)])
        guard let manifest = try? JSONDecoder().decode(KoiManifest.self, from: manifestData) else {
            throw KoiPackageError.badManifest
        }
        guard manifest.formatVersion == 1 else {
            throw KoiPackageError.unsupportedVersion(manifest.formatVersion)
        }

        var offset = 16 + manifestLength
        var blobs: [Data] = []
        for entry in manifest.files {
            guard isSafe(entry.path) else { throw KoiPackageError.badPath(entry.path) }
            let end = offset + Int(entry.size)
            guard entry.size <= UInt64(bytes.count), end <= bytes.count else { throw KoiPackageError.truncated }
            let blob = Data(bytes[offset..<end])
            guard sha256Hex(blob) == entry.sha256 else { throw KoiPackageError.checksumMismatch(entry.path) }
            blobs.append(blob)
            offset = end
        }
        guard offset == bytes.count else { throw KoiPackageError.truncated }
        return KoiPackage(url: url, manifest: manifest, blobs: blobs)
    }

    private static func readU32(_ bytes: [UInt8], _ offset: Int) -> UInt32 {
        UInt32(bytes[offset])
            | (UInt32(bytes[offset + 1]) << 8)
            | (UInt32(bytes[offset + 2]) << 16)
            | (UInt32(bytes[offset + 3]) << 24)
    }

    /// Chỉ cho phép đường dẫn tương đối an toàn (không .., không tuyệt đối, không backslash).
    static func isSafe(_ path: String) -> Bool {
        guard !path.isEmpty, !path.hasPrefix("/"), !path.contains("\\"), !path.contains("\u{0}") else {
            return false
        }
        let parts = path.split(separator: "/", omittingEmptySubsequences: false)
        return parts.allSatisfy { !$0.isEmpty && $0 != "." && $0 != ".." }
    }

    static func sha256Hex(_ data: Data) -> String {
        SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
    }
}
