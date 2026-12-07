import SwiftUI
import AVKit

struct AnalysisView: View {
    let videoURL: URL
    let preparationTime: Double

    @Environment(\.dismiss) private var dismiss

    @State private var player: AVPlayer?
    @State private var annotatedPlayer: AVPlayer?
    @State private var playbackRate: Float = 1.0

    @State private var result: AnalysisResult?
    @State private var isAnalyzing = false
    @State private var errorMessage: String?

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {

                // Original video
                Text("Your Shooting Clip")
                    .font(.title2.bold())

                if let player {
                    VideoPlayer(player: player)
                        .frame(height: 240)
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
                            if player.rate != 0 {
                                player.rate = rate
                            }
                        }
                    }

                    Button("Show Preparation Point") {
                        showPreparation()
                    }
                }

                Text("Preparation point: \(preparationTime, specifier: "%.2f") seconds")

                Divider()

                // Analysis status
                Text("Shooting Analysis")
                    .font(.title2.bold())

                if isAnalyzing {
                    VStack(spacing: 12) {
                        ProgressView()
                        Text("Analyzing your shooting video...")
                            .foregroundStyle(.secondary)
                        Text("This usually takes 5–40 seconds.")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    .frame(maxWidth: .infinity)
                    .padding()
                }

                // Error message
                if let errorMessage {
                    VStack(alignment: .leading, spacing: 8) {
                        Label("Analysis Error", systemImage: "exclamationmark.triangle")
                            .font(.headline)
                            .foregroundStyle(.red)

                        Text(errorMessage)
                            .foregroundStyle(.red)
                    }
                    .padding()
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(Color.red.opacity(0.08))
                    .clipShape(RoundedRectangle(cornerRadius: 12))
                }

                // Actual server results
                if let result {

                    Text("Analysis Results")
                        .font(.title3.bold())

                    Text("Shooting arm: \(result.side.capitalized)")
                    Text("Frames analyzed: \(result.frames)")
                    Text("Frames with person detected: \(result.frames_with_person)")

                    Divider()

                    // Elbow angle
                    VStack(alignment: .leading, spacing: 10) {
                        Label("Elbow Angle", systemImage: "figure.basketball")
                            .font(.headline)

                        Text("Most bent: \(result.most_bent.angle_deg, specifier: "%.1f")°")
                            .font(.title2.bold())
                            .foregroundStyle(.orange)

                        Text("At \(result.most_bent.time_s, specifier: "%.2f") seconds")

                        Text("Most straight: \(result.most_straight.angle_deg, specifier: "%.1f")°")

                        Text("Typical reference range: \(result.reference_range_deg.map(String.init).joined(separator: "–"))°")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
                    }
                    .padding()
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(Color(.secondarySystemBackground))
                    .clipShape(RoundedRectangle(cornerRadius: 14))

                    // Important prototype warning
                    VStack(alignment: .leading, spacing: 8) {
                        Label("Accuracy Notice", systemImage: "info.circle.fill")
                            .font(.headline)
                            .foregroundStyle(.orange)

                        Text(result.note)
                            .font(.subheadline)
                    }
                    .padding()
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(Color.orange.opacity(0.10))
                    .clipShape(RoundedRectangle(cornerRadius: 14))

                    Divider()

                    // Annotated video
                    Text("Annotated Shooting Video")
                        .font(.title3.bold())

                    if let annotatedPlayer {
                        VideoPlayer(player: annotatedPlayer)
                            .frame(height: 260)
                            .clipShape(RoundedRectangle(cornerRadius: 16))
                    } else {
                        Text("The analysis completed, but the annotated video could not be loaded.")
                            .foregroundStyle(.secondary)
                    }

                    Text("This video shows the detected skeleton and elbow angle.")
                        .font(.caption)
                        .foregroundStyle(.secondary)

                    Divider()

                    Text("Additional Feedback")
                        .font(.title3.bold())

                    Text("Foot placement, release angle, and follow-through measurements are not currently provided by the analysis server.")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }

                Button("Back to Shot Selection") {
                    dismiss()
                }
                .buttonStyle(.borderedProminent)
                .tint(.orange)
            }
            .padding()
        }
        .navigationTitle("Feedback & Analysis")
        .navigationBarTitleDisplayMode(.inline)

        .onAppear {
            if player == nil {
                player = AVPlayer(url: videoURL)
                player?.defaultRate = playbackRate
                showPreparation()
            }
        }

        // Automatically start analysis
        .task {
            guard result == nil && !isAnalyzing && errorMessage == nil else {
                return
            }

            await runAnalysis()
        }

        .onDisappear {
            player?.pause()
            annotatedPlayer?.pause()
        }
    }

    // Send video to Python server
    private func runAnalysis() async {
        isAnalyzing = true
        errorMessage = nil

        do {
            let analysis = try await analyze(videoURL: videoURL)

            result = analysis

            // Load the annotated video from the server
            if let videoAddress = URL(
                string: analysis.annotated_video_url,
                relativeTo: Server.baseURL
            )?.absoluteURL {
                annotatedPlayer = AVPlayer(url: videoAddress)
            }

        } catch {
            errorMessage = error.localizedDescription
        }

        isAnalyzing = false
    }

    private func showPreparation() {
        player?.pause()
        player?.seek(
            to: CMTime(
                seconds: preparationTime,
                preferredTimescale: 600
            ),
            toleranceBefore: .zero,
            toleranceAfter: .zero
        )
    }
}
