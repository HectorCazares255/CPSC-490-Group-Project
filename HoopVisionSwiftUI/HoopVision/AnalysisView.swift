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

                // 2. Analysis Loading State vs. Feedback Results
                if isAnalyzing {
                    VStack(spacing: 14) {
                        ProgressView()
                            .scaleEffect(1.2)
                        Text("Analyzing shot mechanics...")
                            .font(.headline)
                        Text("Checking release point, elbow alignment, and follow-through.")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                            .multilineTextAlignment(.center)
                    }
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 40)
                    .background(Color(.secondarySystemBackground))
                    .clipShape(RoundedRectangle(cornerRadius: 16))
                } else {
                    // Overall Summary Header
                    HStack {
                        Text("Shot Breakdown")
                            .font(.title3.bold())
                        Spacer()
                        Text("Score: 84/100")
                            .font(.subheadline.bold())
                            .padding(.horizontal, 12)
                            .padding(.vertical, 6)
                            .background(Color.orange.opacity(0.15))
                            .foregroundStyle(.orange)
                            .clipShape(Capsule())
                    }

                    // Individual Feedback Cards
                    VStack(spacing: 12) {
                        FeedbackCard(
                            title: "Release Angle",
                            status: "48° • Optimal",
                            feedback: "Great arc! Your release falls right inside the ideal 45°–52° window.",
                            icon: "arrow.up.right",
                            color: .green
                        )

                        FeedbackCard(
                            title: "Elbow Alignment",
                            status: "Aligned",
                            feedback: "Shooting elbow stays tucked under the ball through your set point.",
                            icon: "checkmark.circle.fill",
                            color: .green
                        )

                        FeedbackCard(
                            title: "Follow-Through",
                            status: "Needs Work",
                            feedback: "Hold your wrist snap for a half-second longer after the ball leaves your fingertips.",
                            icon: "hand.raised.fill",
                            color: .orange
                        )
                    }

                    // Action Button to Test Another Clip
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
            .padding()
        }
        .navigationTitle("Feedback & Analysis")
        .navigationBarTitleDisplayMode(.inline)
        .onAppear {
            let avPlayer = AVPlayer(url: videoURL)
            player = avPlayer
            avPlayer.play()

            // Simulates processing time; swap this block with Vision/CoreML logic later
            Task {
                try? await Task.sleep(for: .seconds(2))
                withAnimation {
                    isAnalyzing = false
                }
            }
        }
        .onDisappear {
            player?.pause()
        }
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
