# Workspace backdrop

Use [Black Dots.mp4](Black%20Dots.mp4) as the default behind the agent interface. The 20-second loop is silent. [Black Dots.jpg](Black%20Dots.jpg) is a frame from the same film for image-only clients and people who prefer a still background.

During first-time graphical setup, use the current client's appearance control. Keep an existing personal choice unless the owner requests a replacement. Reuse the media if it already appears in the picker. Once configured, leave subsequent changes to the user.

| Client | First-time setup |
| --- | --- |
| OpenBot Desktop | Open **Settings → Appearance → Backdrop**. Select **Upload…** and choose the MP4 from this folder. Verify that the selected backdrop reads **Black Dots.mp4**. The setting applies to every agent on this device. |
| Hermes Desktop with the Wallpaper plugin enabled | Open the command palette and run **Wallpaper: Choose image or video…**. Choose the MP4, then verify that Wallpaper is on and the file is selected. |
| Image-only client | Choose the JPG in the client's background image picker. OpenBot Mobile provides a photo picker under Appearance. Its choice is local to that device. |
| Other graphical client | Use a documented workspace or agent background setting if available. Prefer muted, looping playback and respect reduced motion. |

The Python installers stage these files offline. Applying a preference needs access to the graphical client. If it is unavailable, report that the media is ready and include the path. Terminal-only clients can use the workspace without a backdrop.
