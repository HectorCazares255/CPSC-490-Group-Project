import SwiftUI
import AVKit

struct AnalysisView: View {
    let videoURL: URL
    let preparationTime: Double
    @Environment(\.dismiss) private var dismiss
    @State private var player: AVPlayer?
    @State private var playbackRate: Float = 1.0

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
                }
                Text("Shot Breakdown").font(.title2.bold())
                Text("Preparation point: \(preparationTime, specifier: "%.2f") s into this clip")
                Text("Your clip and preparation point are ready. Analysis isn't connected yet, so these cards don't show measured results.")
                    .foregroundStyle(.secondary)

                VStack(spacing: 12) {
                    FeedbackCard(
                        title: "Elbow Angle",
                        status: "Not measured yet",
                        feedback: "The elbow angle will be measured at your selected preparation point.",
                        icon: "figure.basketball",
                        color: .secondary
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
        .onDisappear { player?.pause() }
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