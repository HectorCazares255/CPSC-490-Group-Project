import SwiftUI
import AVKit

/// Times in the editor refer to the original video. The exported clip starts at zero.
struct PreparedShot: Identifiable {
    let id = UUID()
    let videoURL: URL
    let preparationTime: Double
}

struct ShotReviewView: View {
    let videoURL: URL
    @State private var player: AVPlayer?
    @State private var duration = 0.0
    @State private var start = 0.0
    @State private var end = 0.0
    @State private var position = 0.0
    @State private var preparation: Double?
    @State private var exporting = false
    @State private var errorMessage: String?
    @State private var preparedShot: PreparedShot?

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                Text("Trim the video to one shot. Start just before you lift the ball preparing to shoot and end after you finish the shooting motion.")
                if let player {
                    VideoPlayer(player: player).frame(height: 260)
                }
                if duration > 0 {
                    Group {
                        Text("Clip start: \(start, specifier: "%.2f") s")
                        Slider(value: $start, in: 0...max(0, end - 0.1))
                            .accessibilityLabel("Clip start")
                            .onChange(of: start) { _, _ in trimChanged() }
                        Text("Clip end: \(end, specifier: "%.2f") s")
                        Slider(value: $end, in: min(duration, start + 0.1)...duration)
                            .accessibilityLabel("Clip end")
                            .onChange(of: end) { _, _ in trimChanged() }
                        Text("Move the slider to the moment you start lifting the ball to shoot, while your elbow is still bent and your feet are on the ground.")
                        Text("Preview: \(position, specifier: "%.2f") s")
                        Slider(value: $position, in: start...max(start, end - 0.001))
                            .accessibilityLabel("Preparation preview position")
                            .onChange(of: position) { _, value in seek(value) }
                        Button("Set Preparation Point") {
                            // Seek again so the marked moment is the slider position,
                            // even if the user played the preview with native controls.
                            seek(position)
                            preparation = position
                        }
                        if let preparation {
                            Text("Preparation point: \(preparation - start, specifier: "%.2f") s into the trimmed clip")
                                .foregroundStyle(.secondary)
                        }
                        Button {
                            Task { await exportShot() }
                        } label: {
                            Label("Use This Shot", systemImage: "checkmark")
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(.borderedProminent)
                        .tint(.orange)
                        .disabled(preparation == nil)
                    }
                    .disabled(exporting)
                } else if errorMessage == nil {
                    ProgressView("Loading video...")
                }
                if exporting { ProgressView("Trimming clip...") }
                if let errorMessage {
                    Text(errorMessage).foregroundStyle(.red)
                }
            }
            .padding()
        }
        .navigationTitle("Prepare Shot")
        .navigationBarTitleDisplayMode(.inline)
        .task {
            guard player == nil else { return }
            do {
                let asset = AVURLAsset(url: videoURL)
                let seconds = try await asset.load(.duration).seconds
                guard seconds.isFinite, seconds > 0.1 else {
                    errorMessage = "Choose a video longer than a tenth of a second."
                    return
                }
                duration = seconds
                end = seconds
                player = AVPlayer(url: videoURL)
            } catch {
                errorMessage = "This video couldn't be loaded. Please choose another clip."
            }
        }
        .onDisappear { player?.pause() }
        .sheet(item: $preparedShot) { shot in
            NavigationStack {
                AnalysisView(videoURL: shot.videoURL, preparationTime: shot.preparationTime)
            }
        }
    }

    private func seek(_ seconds: Double) {
        player?.pause()
        player?.seek(to: CMTime(seconds: seconds, preferredTimescale: 600),
                     toleranceBefore: .zero, toleranceAfter: .zero)
    }

    private func trimChanged() {
        position = min(max(position, start), end - 0.001)
        preparation = nil
        seek(position)
    }

    @MainActor
    private func exportShot() async {
        guard let preparation, preparation >= start, preparation < end else { return }
        exporting = true
        errorMessage = nil
        player?.pause()
        defer { exporting = false }
        let asset = AVURLAsset(url: videoURL)
        guard let exporter = AVAssetExportSession(asset: asset, presetName: AVAssetExportPresetHighestQuality),
              exporter.supportedFileTypes.contains(.mp4) else {
            errorMessage = "This video can't be trimmed to MP4. Please try another clip."
            return
        }
        let output = FileManager.default.temporaryDirectory
            .appendingPathComponent("shot-\(UUID().uuidString).mp4")
        exporter.outputURL = output
        exporter.outputFileType = .mp4
        exporter.timeRange = CMTimeRange(
            start: CMTime(seconds: start, preferredTimescale: 600),
            duration: CMTime(seconds: end - start, preferredTimescale: 600))
        await withCheckedContinuation { (continuation: CheckedContinuation<Void, Never>) in
            exporter.exportAsynchronously { continuation.resume() }
        }
        guard exporter.status == .completed else {
            try? FileManager.default.removeItem(at: output)
            errorMessage = "The clip couldn't be trimmed. Please try again."
            return
        }
        preparedShot = PreparedShot(videoURL: output, preparationTime: preparation - start)
    }
}