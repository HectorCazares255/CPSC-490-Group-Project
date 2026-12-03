//
//  AnalysisView.swift
//  HoopVision
//

import SwiftUI
import AVKit

struct AnalysisView: View {
    let videoURL: URL
    @Environment(\.dismiss) private var dismiss

    @State private var player: AVPlayer?
    @State private var playbackRate: Float = 1.0
    @State private var isAnalyzing = true
    @State private var result: AnalysisResult?
    @State private var errorMessage: String?
    @State private var showingAnnotated = false

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                // 1. Video Replay Player
                if let player {
                    VideoPlayer(player: player)
                        .frame(height: 260)
                        .clipShape(RoundedRectangle(cornerRadius: 16))

                    // Playback Speed Controls (Normal vs. Slow-Mo)
                    HStack {
                        Text("Playback Speed")
                            .font(.subheadline.bold())
                            .foregroundStyle(.secondary)

                        Spacer()

                        Picker("Speed", selection: $playbackRate) {
                            Text("0.25x").tag(Float(0.25))
                            Text("0.5x").tag(Float(0.5))
                            Text("1.0x").tag(Float(1.0))
                        }
                        .pickerStyle(.segmented)
                        .frame(width: 200)
                        .onChange(of: playbackRate) { _, newRate in
                            player.rate = newRate
                        }
                    }
                    .padding(.horizontal, 4)
                }

                // 2. Loading, error, or real results from the server
                if isAnalyzing {
                    VStack(spacing: 14) {
                        ProgressView()
                            .scaleEffect(1.2)
                        Text("Analyzing shot mechanics...")
                            .font(.headline)
                        Text("Finding the skeleton in every frame. This can take up to a minute.")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                            .multilineTextAlignment(.center)
                    }
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 40)
                    .background(Color(.secondarySystemBackground))
                    .clipShape(RoundedRectangle(cornerRadius: 16))
                } else if let errorMessage {
                    FeedbackCard(
                        title: "Could not analyze",
                        status: "Error",
                        feedback: errorMessage,
                        icon: "exclamationmark.triangle.fill",
                        color: .red
                    )
                    retryButtons
                } else if let result {
                    Text("Shot Breakdown")
                        .font(.title3.bold())

                    let low = Double(result.reference_range_deg.first ?? 50)
                    let high = Double(result.reference_range_deg.last ?? 69)
                    let bent = result.most_bent.angle_deg
                    let inRange = bent >= low && bent <= high

                    VStack(spacing: 12) {
                        FeedbackCard(
                            title: "Most Bent Elbow",
                            status: String(format: "%.0f° at %.1f s", bent, result.most_bent.time_s),
                            feedback: "Typical early-shot range for proficient shooters is \(Int(low))°–\(Int(high))°. This reading is \(inRange ? "inside" : "outside") that range.",
                            icon: "figure.basketball",
                            color: inRange ? .green : .orange
                        )

                        FeedbackCard(
                            title: "Most Straight Elbow",
                            status: String(format: "%.0f° at %.1f s", result.most_straight.angle_deg, result.most_straight.time_s),
                            feedback: "Measured on the \(result.side) arm in \(result.frames_with_person) of \(result.frames) frames.",
                            icon: "arrow.up.right",
                            color: .blue
                        )

                        // Keep this card: our hand checks found the angle reads about 21 to 24 degrees high.
                        FeedbackCard(
                            title: "Prototype Estimate",
                            status: "Not exact",
                            feedback: result.note,
                            icon: "info.circle.fill",
                            color: .gray
                        )
                    }

                    retryButtons
                }
            }
            .padding()
        }
        .navigationTitle("Feedback & Analysis")
        .navigationBarTitleDisplayMode(.inline)
        .task {
            // Show the original clip while the server works.
            let avPlayer = AVPlayer(url: videoURL)
            player = avPlayer
            avPlayer.play()
            await runAnalysis()
        }
        .onDisappear {
            player?.pause()
        }
    }

    private func runAnalysis() async {
        isAnalyzing = true
        errorMessage = nil
        do {
            let r = try await analyze(videoURL: videoURL)
            result = r
            // Swap to the video with the skeleton and live elbow angle drawn on it.
            if let url = URL(string: r.annotated_video_url, relativeTo: Server.baseURL) {
                player?.pause()
                let annotated = AVPlayer(url: url)
                player = annotated
                showingAnnotated = true
                annotated.play()
            }
        } catch {
            errorMessage = (error as? LocalizedError)?.errorDescription
                ?? "Could not reach the analysis server. Is it running?"
        }
        withAnimation { isAnalyzing = false }
    }

    @ViewBuilder
    private var retryButtons: some View {
        if errorMessage != nil {
            Button {
                Task { await runAnalysis() }
            } label: {
                Label("Try Again", systemImage: "arrow.clockwise")
                    .font(.headline)
                    .padding()
                    .frame(maxWidth: .infinity)
                    .background(Color(.secondarySystemBackground))
                    .foregroundStyle(.primary)
                    .clipShape(RoundedRectangle(cornerRadius: 14))
            }
        }
        Button {
            dismiss()
        } label: {
            Label("Analyze Another Video", systemImage: "arrow.counterclockwise")
                .font(.headline)
                .padding()
                .frame(maxWidth: .infinity)
                .background(Color.orange)
                .foregroundStyle(.white)
                .clipShape(RoundedRectangle(cornerRadius: 14))
        }
        .padding(.top, 8)
    }
}

// Reusable UI component for each metric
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
                    .padding(.vertical, 4)
                    .background(color.opacity(0.15))
                    .foregroundStyle(color)
                    .clipShape(Capsule())
            }

            Text(feedback)
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .padding()
        .background(Color(.secondarySystemBackground))
        .clipShape(RoundedRectangle(cornerRadius: 14))
    }
}

#Preview {
    NavigationStack {
        AnalysisView(videoURL: URL(filePath: "/dev/null"))
    }
}
