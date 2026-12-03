import SwiftUI
import AVKit

struct AnalysisView: View {
    let videoURL: URL
    let preparationTime: Double
    @Environment(\.dismiss) private var dismiss
    @State private var player: AVPlayer?
    @State private var playbackRate: Float = 1.0
    @State private var result: AnalysisResult?
    @State private var errorMessage: String?
    @State private var isAnalyzing = true
    @State private var showingSkeleton = false

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                if let player {
                    VideoPlayer(player: player)
                        .frame(height: 260)
                        .clipShape(RoundedRectangle(cornerRadius: 16))

                    HStack {
                        Text("Playback Speed").font(.subheadline.bold())
                        Spacer()
                        Picker("Playback Speed", selection: $playbackRate) {
                            Text("0.25x").tag(Float(0.25))
                            Text("0.5x").tag(Float(0.5))
                            Text("1.0x").tag(Float(1.0))
                        }
                        .pickerStyle(.segmented)
                        .frame(maxWidth: 220)
                        .onChange(of: playbackRate) { _, rate in
                            player.defaultRate = rate
                            if player.rate != 0 { player.rate = rate }
                        }
                    }
                    Button("Show Preparation Point") { showPreparation() }
                    if result != nil {
                        Button(showingSkeleton ? "Show Original Video" : "Show Skeleton Video") { toggleSkeleton() }
                    }
                }
                Text("Shot Breakdown").font(.title2.bold())
                Text("Preparation point: \(preparationTime, specifier: "%.2f") s into this clip")
                if isAnalyzing {
                    ProgressView("Analyzing your shot (this can take up to a minute)...")
                } else if let errorMessage {
                    Text(errorMessage).foregroundStyle(.red)
                    Button("Try Again") { Task { await runAnalysis() } }
                } else {
                    Text("Your shot was analyzed on the demo server. The elbow angle is a prototype estimate.")
                        .foregroundStyle(.secondary)
                }

                VStack(spacing: 12) {
                    FeedbackCard(
                        title: "Elbow Angle",
                        status: elbowStatus,
                        feedback: elbowFeedback,
                        icon: "figure.basketball",
                        color: elbowAtPreparation == nil ? .secondary : .blue
                    )
                    FeedbackCard(
                        title: "Foot Placement",
                        status: "Not measured yet",
                        feedback: "Foot placement and consistency feedback haven't been connected yet.",
                        icon: "shoeprints.fill",
                        color: .secondary
                    )
                    FeedbackCard(
                        title: "Release Angle",
                        status: "Not measured yet",
                        feedback: "This optional measurement would need a separate release point. It won't use the preparation point.",
                        icon: "arrow.up.right",
                        color: .secondary
                    )
                    FeedbackCard(
                        title: "Follow-Through",
                        status: "Not measured yet",
                        feedback: "Automatic follow-through feedback isn't implemented. You can review the motion using slow playback.",
                        icon: "hand.raised.fill",
                        color: .secondary
                    )
                }
                Button("Adjust Selection") { dismiss() }
                    .buttonStyle(.borderedProminent)
                    .tint(.orange)
            }
            .padding()
        }
        .navigationTitle("Feedback & Analysis")
        .navigationBarTitleDisplayMode(.inline)
        .onAppear {
            player = AVPlayer(url: videoURL)
            player?.defaultRate = playbackRate
            showPreparation()
        }
        .task { await runAnalysis() }
        .onDisappear { player?.pause() }
    }

    // Elbow angle in the frame at the preparation point (the server returns one angle per frame).
    private var elbowAtPreparation: Double? {
        guard let result,
              let step = result.fps_time_s, step > 0,
              let angles = result.angle_deg_per_frame, !angles.isEmpty else { return nil }
        let index = min(max(Int((preparationTime / step).rounded()), 0), angles.count - 1)
        return angles[index]
    }

    private var elbowStatus: String {
        if isAnalyzing { return "Measuring..." }
        if let angle = elbowAtPreparation { return String(format: "%.0f° (estimate)", angle) }
        return errorMessage == nil ? "Not measured" : "Unavailable"
    }

    private var elbowFeedback: String {
        guard let result else {
            return isAnalyzing ? "Measuring the elbow angle at your preparation point." : "The server could not measure the elbow angle."
        }
        guard let angle = elbowAtPreparation else {
            return "The elbow was not clearly visible at your preparation point."
        }
        let low = result.reference_range_deg.first ?? 50
        let high = result.reference_range_deg.last ?? 69
        return "Measured at your preparation point on the \(result.side) arm: \(Int(angle.rounded()))°. A typical early-shot range is \(low)° to \(high)°. \(result.note)"
    }

    @MainActor
    private func runAnalysis() async {
        isAnalyzing = true
        errorMessage = nil
        do {
            result = try await analyze(videoURL: videoURL)
        } catch {
            errorMessage = (error as? LocalizedError)?.errorDescription
                ?? "Could not reach the analysis server. Is it running?"
        }
        isAnalyzing = false
    }

    private func toggleSkeleton() {
        guard let result else { return }
        let url: URL?
        if showingSkeleton {
            url = videoURL
        } else {
            url = URL(string: result.annotated_video_url, relativeTo: Server.baseURL)
        }
        guard let url else { return }
        player?.pause()
        player = AVPlayer(url: url)
        player?.defaultRate = playbackRate
        showingSkeleton.toggle()
        showPreparation()
    }

    private func showPreparation() {
        player?.pause()
        player?.seek(to: CMTime(seconds: preparationTime, preferredTimescale: 600),
                     toleranceBefore: .zero, toleranceAfter: .zero)
    }
}

struct FeedbackCard: View {
    let title: String
    let status: String
    let feedback: String
    let icon: String
    let color: Color

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Label(title, systemImage: icon)
                    .font(.headline)
                    .foregroundStyle(color)
                Spacer()
                Text(status)
                    .font(.caption.bold())
                    .padding(.horizontal, 10)
                    .padding(.vertical, 6)
                    .background(color.opacity(0.15))
                    .foregroundStyle(color)
                    .clipShape(Capsule())
            }
            Text(feedback)
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .padding()
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color(.secondarySystemBackground))
        .clipShape(RoundedRectangle(cornerRadius: 14))
    }
}

#Preview {
    NavigationStack {
        AnalysisView(videoURL: URL(filePath: "/dev/null"), preparationTime: 0)
    }
}