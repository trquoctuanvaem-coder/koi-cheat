import Foundation

/// Một data container tìm thấy trong /private/var/mobile/Containers/Data/Application.
struct TargetContainer: Identifiable, Hashable {
    let id: String          // UUID folder
    let path: String        // /private/var/mobile/Containers/Data/Application/<UUID>
    let bundleID: String

    var isTarget: Bool { bundleID == SandboxService.targetBundleID }
}

enum SandboxService {
    static let targetBundleID = "com.garena.game.kgvn"
    static let applicationRoot = "/private/var/mobile/Containers/Data/Application"

    /// Bước 1: kết nối XPC tới siriactionsd qua shim hotd0g.
    static func connect() -> (ok: Bool, detail: String) {
        let result = Hotd0gBridge.connect()
        if result.koiBool("ok") {
            return (true, "hotd0g kết nối OK — control: \(result.koiString("control"))")
        }
        let error = result.koiString("error")
        return (false, "hotd0g kết nối thất bại: \(error.isEmpty ? "không rõ" : error)")
    }

    /// Bước 2: xin sandbox extension cho cây Data/Application (PhotosFileProvider → fallback LocalStorage fid).
    static func reachApplications() -> (ok: Bool, detail: String) {
        let photos = Hotd0gBridge.photosGrant(applicationRoot)
        let st = Hotd0gBridge.status(applicationRoot)
        let listable = st.koiBool("listable")
        let writable = st.koiBool("writable")
        let entries = (st["entryCount"] as? NSNumber)?.intValue ?? -1
        let tokCls = photos.koiString("tokenClass")

        if photos.koiBool("ok") && listable && entries > 0 {
            return (true, "Đã mở khoá Data/Application (photos, \(tokCls), entries=\(entries), w=\(writable ? 1 : 0))")
        }

        let fid = Hotd0gBridge.fidGrant(applicationRoot)
        let st2 = Hotd0gBridge.status(applicationRoot)
        let list2 = st2.koiBool("listable")
        let ent2 = (st2["entryCount"] as? NSNumber)?.intValue ?? -1
        if fid.koiBool("ok") || list2 || photos.koiBool("ok") {
            return (true, "Mở khoá Data/Application (photos=\(photos.koiBool("ok") ? 1 : 0)/\(tokCls)/e=\(entries), fid=\(fid.koiBool("ok") ? 1 : 0)/e=\(ent2))")
        }

        let error = photos.koiString("error")
        let fidErr = fid.koiString("detail")
        return (false, "Mở khoá thất bại: photos=\(error) | fid=\(fidErr)")
    }

    /// Bước 3: liệt kê thư mục container và nhận diện Liên Quân qua marker tệp thực tế (iOS 18+/26+ ẩn metadata.plist).
    static func scanContainers(log: (String) -> Void = { _ in }) -> [TargetContainer] {
        let fm = FileManager.default
        var dirs: [String] = []

        if let names = try? fm.contentsOfDirectory(atPath: applicationRoot), !names.isEmpty {
            dirs = names.map { applicationRoot + "/" + $0 }
            log("FileManager liệt kê \(dirs.count) mục")
        } else {
            let listed = Hotd0gBridge.list(applicationRoot)
            if let entries = listed["entries"] as? [[String: Any]], !entries.isEmpty {
                dirs = entries.compactMap { $0["path"] as? String }
                log("hd_list liệt kê \(dirs.count) mục")
            } else {
                let errNo = (listed["errnoValue"] as? NSNumber)?.intValue ?? -1
                log("hd_list trả về 0 mục (errno=\(errNo)), chuyển sang quét inode (fsgetpath)…")
                let sweep = Hotd0gBridge.inodeSweep(maxInodes: 1_200_000, seconds: 8.0)
                if let paths = sweep["paths"] as? [[String: Any]] {
                    var seen = Set<String>()
                    for item in paths {
                        guard var p = item["path"] as? String else { continue }
                        if p.hasPrefix("/var/") { p = "/private" + p }
                        guard p.hasPrefix(applicationRoot + "/") else { continue }
                        let rest = String(p.dropFirst((applicationRoot + "/").count))
                        guard let uuid = rest.split(separator: "/").first,
                              UUID(uuidString: String(uuid)) != nil else { continue }
                        let base = applicationRoot + "/" + uuid
                        if seen.insert(base).inserted { dirs.append(base) }
                    }
                    log("inode sweep tìm thấy \(dirs.count) container UUID")
                }
            }
        }

        let targetMarkers = [
            "Library/Preferences/\(targetBundleID).plist",
            "Library/Caches/\(targetBundleID)",
            "Library/Saved Application State/\(targetBundleID).savedState",
            "Documents/Resources/1.64.1/Thanos"
        ]

        var containers: [TargetContainer] = []
        for base in dirs {
            let uuid = (base as NSString).lastPathComponent
            guard UUID(uuidString: uuid) != nil else { continue }

            // 1) Kiểm tra nhanh dấu hiệu nhận diện trực tiếp của Liên Quân (không cần metadata.plist)
            if let hit = targetMarkers.first(where: { fm.fileExists(atPath: base + "/" + $0) }) {
                log("Khớp Liên Quân [\(uuid.prefix(8))] qua \(hit)")
                containers.append(TargetContainer(id: uuid, path: base, bundleID: targetBundleID))
                continue
            }

            // 2) Fallback: đọc metadata plist nếu tồn tại
            let metadataPath = base + "/.com.apple.mobile_container_manager.metadata.plist"
            if let data = try? Data(contentsOf: URL(fileURLWithPath: metadataPath)),
               let plist = try? PropertyListSerialization.propertyList(
                   from: data, options: [], format: nil) as? [String: Any],
               let bundleID = plist["MCMMetadataIdentifier"] as? String {
                containers.append(TargetContainer(id: uuid, path: base, bundleID: bundleID))
            }
        }
        return containers.sorted {
            if $0.isTarget != $1.isTarget { return $0.isTarget }
            return $0.bundleID < $1.bundleID
        }
    }

    /// Bảo đảm container cụ thể đọc/ghi được; thử photosGrant trước rồi fallback fidGrant.
    static func ensureGrant(for container: TargetContainer, log: (String) -> Void = { _ in }) -> Bool {
        let before = Hotd0gBridge.status(container.path)
        if before.koiBool("readable") && before.koiBool("writable") { return true }

        let p = Hotd0gBridge.photosGrant(container.path)
        let st1 = Hotd0gBridge.status(container.path)
        log("grant photos \(container.id.prefix(8)): ok=\(p.koiBool("ok")) r=\(st1.koiBool("readable")) w=\(st1.koiBool("writable"))")
        if st1.koiBool("readable") && st1.koiBool("writable") { return true }

        let f = Hotd0gBridge.fidGrant(container.path)
        let st2 = Hotd0gBridge.status(container.path)
        log("grant fid \(container.id.prefix(8)): ok=\(f.koiBool("ok")) r=\(st2.koiBool("readable")) w=\(st2.koiBool("writable"))")
        return st2.koiBool("readable") && st2.koiBool("writable")
    }
}
