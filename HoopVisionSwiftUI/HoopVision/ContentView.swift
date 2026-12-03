//
//  ContentView.swift
//  HoopVision
//

import SwiftUI
import PhotosUI
import AVKit

struct ContentView: View {
    @State private var selectedItem: PhotosPickerItem?
    @State private var selectedVideoURL: URL?
    @State private var player: AVPlayer?
    @State private var isLoading = false

    var body: some View {
        VStack(spacing: 24) {
            // Video Preview Area
            if let player {
                VideoPlayer(player: player)
                    .frame(height: 300)
                    .clipShape(RoundedRectangle(cornerRadius: 16))
                    .onAppear {
                        player.play()
                    }
            } else if isLoading {
                ProgressView("Preparing MP4...")
                    .frame(height: 300)
                    .frame(maxWidth: .infinity)
                    .background(Color(.secondarySystemBackground))
                    .clipShape(RoundedRectangle(cornerRadius: 16))
            } else {
                ContentUnavailableView(
                    "No Video Selected",
                    systemImage: "video.badge.plus",
                    description: Text("Choose a basketball clip from your gallery to analyze.")
                )
                .frame(height: 300)
                .background(Color(.secondarySystemBackground))
                .clipShape(RoundedRectangle(cornerRadius: 16))
            }

            Spacer()

            // Action Buttons
            VStack(spacing: 12) {
                // 1. Open Photo Gallery (filtered to videos only)
                PhotosPicker(
                    selection: $selectedItem,
                    matching: .videos,
                    photoLibrary: .shared()
                ) {
                    Label(
                        selectedVideoURL == nil ? "Choose Video from Gallery" : "Choose Different Video",
                        systemImage: "photo.on.rectangle"
                    )
                    .font(.headline)
                    .padding()
                    .frame(maxWidth: .infinity)
                    .background(selectedVideoURL == nil ? Color.orange : Color(.secondarySystemBackground))
                    .foregroundStyle(selectedVideoURL == nil ? .white : .primary)
                    .clipShape(RoundedRectangle(cornerRadius: 14))
                }

                // 2. Proceed to Analysis Screen (appears once a video is ready)
                if let selectedVideoURL {
                    NavigationLink {
                        ShotReviewView(videoURL: selectedVideoURL)
                    } label: {
                        Label("Trim and Select Shot", systemImage: "scissors")
                            .font(.headline)
                            .padding()
                            .frame(maxWidth: .infinity)
                            .background(Color.orange)
                            .foregroundStyle(.white)
                            .clipShape(RoundedRectangle(cornerRadius: 14))
                    }
                    .simultaneousGesture(TapGesture().onEnded {
                        player?.pause()
                    })
                }
            }
        }
        .padding()
        .navigationTitle("Select Clip")
        .navigationBarTitleDisplayMode(.inline)
        .onChange(of: selectedItem) {_, newItem in
            guard let newItem else { return }
            isLoading = true
            player?.pause()

            Task {
                defer { isLoading = false }
                if let movie = try? await newItem.loadTransferable(type: Movie.self) {
                    selectedVideoURL = movie.url
                    player = AVPlayer(url: movie.url)
                }
            }
        }
    }
}

#Preview {
    // Wrapped in NavigationStack here just so the Xcode Canvas preview shows the title bar
    NavigationStack {
        ContentView()
    }
}