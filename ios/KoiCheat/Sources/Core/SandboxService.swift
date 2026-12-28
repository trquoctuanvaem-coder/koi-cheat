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

    /// Bước 2: xin sandbox extension cho cả cây Data/Application (PhotosFileProvider traversal).
    static func reachApplications() -> (ok: Bool, detail: String) {
        let result = Hotd0gBridge.photosGrant(applicationRoot)
        if result.koiBool("ok") {
            return (true, "Đã thoát sandbox: mở khoá \(applicationRoot)")
        }
        let error = result.koiString("error")
        return (false, "PhotosFileProvider grant thất bại: \(error.isEmpty ? "không rõ" : error)")
    }

    /// Bước 3: đọc metadata plist của từng container để ánh xạ UUID → bundle id.
    static func scanContainers() -> [TargetContainer] {
        let fm = FileManager.default
        guard let names = try? fm.contentsOfDirectory(atPath: applicationRoot) else { return [] }
        var containers: [TargetContainer] = []
        for name in names {
            let base = applicationRoot + "/" + name
            let metadataPath = base + "/.com.apple.mobile_container_manager.metadata.plist"
            guard let data = try? Data(contentsOf: URL(fileURLWithPath: metadataPath)),
                  let plist = try? PropertyListSerialization.propertyList(
                      from: data, options: [], format: nil) as? [String: Any],
                  let bundleID = plist["MCMMetadataIdentifier"] as? String
            else { continue }
            containers.append(TargetContainer(id: name, path: base, bundleID: bundleID))
        }
        return containers.sorted {
            if $0.isTarget != $1.isTarget { return $0.isTarget }
            return $0.bundleID < $1.bundleID
        }
    }

    /// Bảo đảm container cụ thể đọc/ghi được; nếu chưa thì xin thêm grant theo path.
    static func ensureGrant(for container: TargetContainer) -> Bool {
        let before = Hotd0gBridge.status(container.path)
        if before.koiBool("readable") && before.koiBool("listable") { return true }
        let result = Hotd0gBridge.photosGrant(container.path)
        return result.koiBool("ok")
    }
}
