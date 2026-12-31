import Foundation

/// Cầu nối Swift ↔ Hotd0gShim (Objective-C, GPL-3.0 — lostfnm/hotd0g).
/// Mọi hàm grant đều chặn tối đa ~8 giây bên trong shim: chỉ gọi từ background queue.
enum Hotd0gBridge {
    private static let lock = NSRecursiveLock()
    private static var loggerInstalled = false

    static func installLogger(_ sink: @escaping (String) -> Void) {
        lock.lock()
        defer { lock.unlock() }
        guard !loggerInstalled else { return }
        hd_set_logger { line in
            sink(line ?? "")
        }
        loggerInstalled = true
    }

    static func connect() -> [String: Any] {
        normalize(hd_connect())
    }

    static func grant(_ path: String) -> [String: Any] {
        normalize(hd_grant(path))
    }

    static func photosGrant(_ path: String) -> [String: Any] {
        normalize(hd_photos_grant(path))
    }

    static func fidGrant(_ path: String) -> [String: Any] {
        normalize(hd_fid_grant(path))
    }

    static func inodeSweep(maxInodes: UInt64 = 1_200_000, seconds: Double = 8.0) -> [String: Any] {
        normalize(hd_inode_sweep(maxInodes, seconds))
    }

    static func status(_ path: String) -> [String: Any] {
        normalize(hd_status(path))
    }

    static func list(_ path: String) -> [String: Any] {
        normalize(hd_list(path))
    }

    static func identity() -> [String: Any] {
        normalize(hd_identity())
    }

    static func openApp(bundleID: String) -> [String: Any] {
        normalize(hd_open_app(bundleID))
    }

    static func read(_ path: String, offset: UInt64 = 0, maxBytes: UInt64 = 1 << 20) -> (data: Data, size: UInt64) {
        let result = normalize(hd_read(path, offset, maxBytes))
        let data = (result["data"] as? Data) ?? Data()
        let size = (result["size"] as? NSNumber)?.uint64Value ?? 0
        return (data, size)
    }

    static func normalize(_ value: Any?) -> [String: Any] {
        guard let dict = value as? [AnyHashable: Any] else { return [:] }
        var out: [String: Any] = [:]
        for (key, item) in dict {
            if let key = key as? String {
                out[key] = item
            }
        }
        return out
    }
}

extension Dictionary where Key == String, Value == Any {
    func koiBool(_ key: String) -> Bool {
        if let value = self[key] as? Bool { return value }
        if let value = self[key] as? NSNumber { return value.boolValue }
        return false
    }

    func koiString(_ key: String) -> String {
        if let value = self[key] as? String { return value }
        if let value = self[key] as? NSNumber { return value.stringValue }
        return ""
    }
}
