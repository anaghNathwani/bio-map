import SwiftUI

/// Screens whose own controls sit where the pill would (the full-screen camera's shutter) hide it while they are visible.
@MainActor
final class UploadPillVisibility: ObservableObject {
    static let shared = UploadPillVisibility()
    @Published private(set) var hiders = 0
    func hide() { hiders += 1 }
    func show() { hiders = max(0, hiders - 1) }
}

/// A small pill above the tab bar, on every tab, while sightings are waiting to send. Tap it to see the queue.
struct UploadStatusPill: View {
    @Environment(\.colorScheme) private var scheme
    @ObservedObject private var manager = UploadManager.shared
    @ObservedObject private var visibility = UploadPillVisibility.shared
    @State private var showQueue = false
    @State private var showDone = false

    private enum Content { case uploading(Int), waiting(Int, offline: Bool), failed(Int), done }

    private var content: Content? {
        if visibility.hiders > 0 { return nil }
        let mine = manager.mine
        let active = mine.filter { $0.state != .failed }
        if manager.isOnline, mine.contains(where: { $0.state == .uploading }) { return .uploading(active.count) }
        if !active.isEmpty { return .waiting(active.count, offline: !manager.isOnline) }
        if !mine.isEmpty { return .failed(mine.count) }
        if showDone { return .done }
        return nil
    }

    var body: some View {
        let c = ThemeColors(scheme: scheme)
        Group {
            if let content {
                Button { showQueue = true } label: {
                    HStack(spacing: 8) {
                        switch content {
                        case .uploading(let n):
                            ProgressView().controlSize(.small)
                            Text(n > 1 ? "Uploading · \(n) in queue" : "Uploading…")
                        case .waiting(let n, let offline):
                            Image(systemName: offline ? "wifi.slash" : "clock.arrow.circlepath")
                            Text(offline ? "Waiting for connection · \(n)" : "Retrying · \(n)")
                        case .failed(let n):
                            Image(systemName: "exclamationmark.triangle.fill").foregroundStyle(.orange)
                            Text(n == 1 ? "1 upload needs attention" : "\(n) uploads need attention")
                        case .done:
                            Image(systemName: "checkmark.circle.fill").foregroundStyle(c.accent)
                            Text("Uploaded")
                        }
                    }
                    .font(Theme.sansMedium(13))
                    .foregroundStyle(c.fg)
                    .padding(.horizontal, 14).padding(.vertical, 9)
                    .background(c.bgRaised, in: Capsule())
                    .overlay(Capsule().strokeBorder(c.rule, lineWidth: 1))
                    .shadow(color: .black.opacity(0.12), radius: 6, y: 2)
                }
                .buttonStyle(.plain)
                .accessibilityHint("Shows what is waiting to upload")
                .transition(.move(edge: .bottom).combined(with: .opacity))
            }
        }
        .animation(.easeInOut(duration: 0.2), value: manager.items)
        .onChange(of: manager.finishedCount) { _, _ in
            showDone = true
            Task { try? await Task.sleep(nanoseconds: 2_500_000_000); showDone = false }
        }
        .sheet(isPresented: $showQueue) { UploadQueueView() }
    }
}

/// Everything waiting to upload, with a way to retry or remove each one.
struct UploadQueueView: View {
    @Environment(\.colorScheme) private var scheme
    @Environment(\.dismiss) private var dismiss
    @ObservedObject private var manager = UploadManager.shared

    var body: some View {
        let c = ThemeColors(scheme: scheme)
        NavigationStack {
            List {
                if manager.mine.isEmpty {
                    VStack(spacing: 8) {
                        Image(systemName: "checkmark.circle").font(.system(size: 34)).foregroundStyle(c.accent)
                        Text("Nothing is waiting.").font(Theme.sansSemibold(16)).foregroundStyle(c.fg)
                        Text("Your sightings are on the map.").font(Theme.sans(13)).foregroundStyle(c.fgSoft)
                    }
                    .frame(maxWidth: .infinity).padding(.vertical, 40)
                    .listRowBackground(c.bg)
                } else {
                    Section {
                        ForEach(manager.mine) { item in row(item, c) }
                    } footer: {
                        Text("These send one at a time and keep trying on their own, even after you close the app. You can keep using BioMap meanwhile.")
                    }
                }
            }
            .scrollContentBackground(.hidden)
            .background(c.bg)
            .navigationTitle("Upload queue")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .confirmationAction) { Button("Done") { dismiss() } } }
        }
        .presentationDetents([.medium, .large])
    }

    private func row(_ item: QueuedUpload, _ c: ThemeColors) -> some View {
        HStack(spacing: 12) {
            QueueThumbnail(item: item, url: manager.fileURL(for: item))
                .frame(width: 48, height: 48)
                .clipShape(RoundedRectangle(cornerRadius: 10, style: .continuous))
            VStack(alignment: .leading, spacing: 3) {
                Text(item.aiSpecies ?? (item.kind == .photo ? "Photo sighting" : "Sound sighting"))
                    .font(Theme.sansSemibold(14)).foregroundStyle(c.fg)
                Text(status(item)).font(Theme.sans(12)).foregroundStyle(item.state == .failed ? .red : c.fgSoft)
            }
            Spacer()
            switch item.state {
            case .uploading: ProgressView()
            case .failed:
                Button("Retry") { manager.retry(item.id) }.font(Theme.sansMedium(13)).buttonStyle(.borderless)
            case .waiting: EmptyView()
            }
        }
        .listRowBackground(c.bg)
        .swipeActions {
            if item.state != .uploading {
                Button(role: .destructive) { manager.remove(item.id) } label: { Label("Remove", systemImage: "trash") }
            }
        }
    }

    private func status(_ item: QueuedUpload) -> String {
        switch item.state {
        case .uploading: return manager.isOnline ? "Uploading…" : "Waiting for connection"
        case .waiting:
            if !manager.isOnline { return "Waiting for connection" }
            return item.attempts > 0 ? "Will retry shortly" : "Waiting its turn"
        case .failed: return "Couldn't send. Swipe to remove, or retry."
        }
    }
}

private struct QueueThumbnail: View {
    @Environment(\.colorScheme) private var scheme
    let item: QueuedUpload
    let url: URL
    @State private var image: UIImage?

    var body: some View {
        let c = ThemeColors(scheme: scheme)
        ZStack {
            if let image {
                Image(uiImage: image).resizable().scaledToFill()
            } else {
                c.fg
                Image(systemName: item.kind == .audio ? "waveform" : "photo").foregroundStyle(c.bg)
            }
        }
        .task(id: item.id) {
            guard item.kind == .photo else { return }
            image = await Task.detached(priority: .utility) {
                UIImage(contentsOfFile: url.path)?.preparingThumbnail(of: CGSize(width: 120, height: 120))
            }.value
        }
    }
}
