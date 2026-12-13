## Version 068
- Thin mats (under 4 cm) no longer count as a surface a projector stands on.
- Scene lights and scene cameras no longer get a body or stand. A new switch ("real light/camera") adds them for real kit.
- Walls and screens can be one-sided: see-through from behind, solid from the front.
- Rooms can leave a wall out (scene file: openSides), so two rooms can join.

# Splatbox changelog
Newest first. Stable = the main link. Each version is also a git tag (v018 etc.) you can roll back to.

## Version 067
- New: **Add item** (Pre-viz, Build). 17 simple solid items: person, seated person, chair, bench, table, beanbag, stage, truss tower, false wall, screen, laptop desk, mixing desk, door, window, pillar, stairs, scale cube. Each has size and colour settings and is rebuilt in the walk-around.
- New: **Row or grid tool.** Set the item, how many, how many per row and the gaps. Each one is numbered (Chair 1, Chair 2...) and still moves on its own. The Objects list folds them into one line.
- New: **bodies and linked stands** for projectors, speakers, lights and cameras. Stand buttons: Automatic, Tripod, Ceiling mount, Wall mount, On the floor, None. A live line says what Automatic is using. The stand follows the object as you move it, and can be hidden. A pole length setting covers a ceiling mount with no room.
- New: **light models** (par can, fresnel, LED panel, softbox, moving head, bulb).
- New: **room colours.** Wall, floor and ceiling are set separately.
- New: **windows and doors cut real holes in room walls.** Windows can have a blind or curtain with an Open slider (also in the walk-around).
- New: **time of day.** Under Room light: switch on Simulate daylight, set the time and which way the sun comes from. Also a Time of day slider in the walk-around. It is a sun light only: it does not yet make window-shaped patches of light.
- Changed: bodies and stands are drawn but do not cast shadows.
- Changed: the walk-around toggle is now "Show stands" and covers every kind of object.

## Version 066
- New: **projectors have a physical model** (body and lens) in the editor and in the walk-around. It turns and moves with the projector.
- New: **stands.** Each projector has a Stand setting: Automatic (a tripod when it is off the floor, nothing on the floor), Tripod, Ceiling mount, None. A ceiling mount hangs from the room's ceiling if you have a room shape, otherwise from a pole whose length you set. A switch hides the stand. The walk-around has a Show projector stands switch. Saved in the scene file (mount, standVisible, poleLength).
- New: **Room light.** A slider under View, Room light (dark to bright), in the editor. It is saved in the scene file and is the starting level in the walk-around, where viewers also get a Room light slider. New pre-viz files start darker (0.15) so projector brightness reads properly.
- Changed: **notes are split.** Project notes (private) stay in your scene file and are never put in the walk-around. Walk-around notes (shown to viewers) are a separate box and the only notes exported. Scene file keys: notes, walkAroundNotes.

## Version 065
- Fixed: **the walk-around could be exported with an old layout after an update.** The files that make the walk-around (viewer.js and the 3D library) were kept in a cache that never refreshed, so a device that had opened Pre-viz once kept exporting with the old viewer, missing newer features such as the grouped sliders and number boxes. They are now fetched from the network first and the cache is only used when you are offline. Open the app twice after updating to pick this up.

## Version 064
- Changed: the **Pre-viz editor menus** are reorganised in the order you work. Rail: **Build** (Shapes, Lights, Camera), **Projectors** (Add projector and speaker, Kit list, Measure and cables), **Notes** (Notes and labels, Job folder), **Sliders**, **View** (Free view, Labels, Grids and axes), **Export** (Save and export, File, Capture, History).
- Changed: the Shapes panel now only holds shapes. Scene file, exports and Update from file moved to Export > Save and export. Job folder moved to Notes. Kit list moved to Projectors. Add projector and Add speaker moved from Lights to Projectors. The Labels on/off button moved to View.
- New: the **Objects window** in Pre-viz folds numbered groups (Balloon 01, 02 ... becomes one "Balloons (36)" row you can open, with an eye to hide or show all) and has a **search box**. A group opens by itself when you pick one of its objects. Splats mode keeps the plain list.
- Changed: the **walk-around** layout. The Controls panel is a side panel (open by default on a wide screen, a sheet above the buttons on a phone) that no longer covers the buttons. Sliders are grouped into sections: one for each projector, Room and set, and Counts. Checkboxes sit on the same line as their name.
- New: every walk-around slider has a **number box** beside it with its unit (m, lm, :1, x, of N). Type a value and press Enter; a value past the end is held at the end. The slider and box follow each other.
- Changed: slider names can be up to 60 characters.

## Version 063
- New: **projector sliders** in the walk-around. A slider can move a projector (across, up, along), change its throw ratio (zoom), lens shift (across, up/down), brightness, or switch it on and off. Moving, zooming or shifting a projector keeps its picture on the same target (turn "Keep the picture on its target" off for a slider to stop that). No keystone correction.
- New: in Add > Walk-around sliders, a new slider type **Projector setting**, and an **Add the base sliders** button. The base set is made from the scene: eight sliders for each projector, a how-many slider for any group of numbered objects (three or more), and show/hide for the eight biggest shapes. Anything you already have is kept.
- Scene file: `controls` entries can now be `{"type":"projector","prop":"x|y|z|throw|shiftX|shiftY|lumens|on","targets":[projector names],"aim":false}`.
- Not done: speaker volume sliders, a picture or video swap slider.

## Version 062
- Changed: the **Pre-viz editor** no longer shows splat-only tools. Bring in (splats, photos), Look, Light the splats and the render modes are hidden there. Import 3D model (.glb, .obj) moved to the Shapes panel. The Splats editor is unchanged.
- New: **projector test grid**. A projector with no picture throws a test grid (lines, border, corner colours, centre circles). Add a picture and it goes away. "Show test grid" / "Hide test grid" on the projector panel brings it back, even over a picture.
- New: **turn a projector off** (and on again) from the projector panel. Off means no picture, no light, no coverage. Kept in the scene file (`off`, `testGrid`) and in the walk-around.
- New: **auto-aim**. On a projector, pick a shape (or "All Balloon (n) - their middle") and the projector turns so the middle of its picture lands there. It stays where it is and keeps its lens shift and roll. No keystone correction.
- New: **Walk-around sliders** editor (Add > Walk-around sliders): add, edit and delete the sliders that appear in the walk-around (show/hide, how many, move, scale, colour). Shows how many shapes each one matches. Use the selected object turns "Balloon 3" into "Balloon*".
- New: **Notes and labels** (Add > Notes and labels). Project notes are kept in the project and the scene file and shown as a Notes button in the walk-around. Any object can have a label: floats over it in the editor (hide with the button, hidden when looking through a camera) and in the walk-around (Labels button).
- New: **Measure and cables** (Add > Measure and cables): straight line, along-the-floor length and with slack between two objects, checked against the cable lengths you have.
- New: a projector's coverage text lists **fixtures, lamps, trusses** (shapes named like that) sitting in its beam.
- Scene file: new optional `label` on objects, `notes` at the top, `off` and `testGrid` on projectors. Update from file carries them.
- Fixed: projector **coverage** for projectors with lens shift or offset. Picture size, distance, angle and lux are now measured from the four picture corners (not the lens axis), and the panel says how much wider the far edge is (keystone). A small object in the beam, like a balloon, no longer counts as the surface.

## Version 061
- New: **launcher**. Splatbox opens on two choices, Splats Editor (everything as before) and Pre-viz Editor. "Switch editor" on the home screen goes back to it. The choice is remembered for the tab.
- New: **Pre-viz Editor, first step**. Pre-viz projects have their own home list. Add > Shapes adds a box, plane, cylinder, sphere or a hollow room, sized in metres (Shape size panel: width, height, depth, colour). Shapes save with the project, duplicate and undo like other objects.
- New: **scene file** (.previz.json): plain text of the shapes, lights and cameras (metres, Y up). Save it from Add > Shapes, hand it to Claude, then "Open scene file" on the Pre-viz home. It always opens as a new project. Splats and imported models are not stored in it.
- New: **walk-around export** (Add > Shapes > Export walk-around). One .html page for a client: orbit, Walk mode (WASD), a button per camera, and optional sliders. It uses Three.js with the editor's own lighting maths, so it looks like the editor (a test compares both pictures; edge smoothing can differ slightly). Shapes, lights and cameras only: splats and imported models are not in it.
- New: the scene file now also holds the background, ambient light and an optional `controls` list (show/hide, count, move, scale, colour) that becomes sliders in the walk-around. Controls are kept with the project.
- New: **.glb export** (Add > Shapes > Export for C4D / Unreal). Shapes with their names, cameras and lights, in metres, Y up. Light strengths are approximate in other programs (they light differently).
- New: **shadows** from sun and spot lights (light panel > Shadows, off by default). Shapes and models cast and receive them; splats do not, and the room does not cast, so the sun shines in through its ceiling. Two shadow lights at most. The walk-around draws the same shadows, and a test compares both pictures.
- New: **stretch** on shapes and 3D models: Size and stretch panel, x / y / z on top of Scale (1 = none). It is saved, copied, kept in the scene file, the .glb and the walk-around. The Scale handle in the view still scales evenly.
- New: **projector** (Add > Lights > Add projector). Place and aim it; set throw ratio, lens shift up/down and left/right, roll, picture shape (16:9, 16:10, 4:3, 1:1), brightness and how far the beam outline is drawn. The outline shows the picture it throws, with an arrow for the top. It does not light the scene. It is kept in the scene file (as `projector`), as a camera with extras in the .glb, and as a Beams button in the walk-around. No picture is thrown yet.
- New: **picture on a projector** (projector panel > Picture > Choose picture or video). The picture is thrown onto shapes inside the beam, lit by the projector's lumens, and stops behind anything in the way (two projectors at most). The file is saved with the project. In the walk-around it is embedded, so clients get one file; a big video is shrunk (1280 px wide, webm) when you export, which takes about as long as the video, so keep the tab open. Sound is not in yet.
- New: **projector coverage** (in the projector panel). It shows what the picture lands on: throw distance, picture size in metres, millimetres per pixel, the angle it hits at (a warning past 20 degrees, since the picture stretches), how much spills off that surface, and a rough lux figure from the lumens. It updates as you move things.
- New: **speaker** (Add > Lights > Add speaker). Pick a sound (mp3, wav, ogg); it loops from where the speaker stands and gets louder as the view gets closer, panned left/right with the view. Volume, and a "full volume within" distance with rings in the view. Press Play sound in its panel. Saved with the project, in the scene file (without the sound), the .glb (as a named node) and embedded in the walk-around, which has a Sound button.
- New: **speakers for a video's sound.** A projector with a video has an "Add speaker for this video's sound" button (greyed out if the video has no sound track). Add as many as you like: they all play the same video, so they stay in step, and each one is louder the nearer you are. Kept in the scene file (`videoOf`), the .glb and the walk-around (the video keeps its sound when shrunk on export).
- Changed: projectors and speakers now say "Projector" and "Speaker" in the panel header and have their own "Projectors and sound" section in the Add menu (they are not lights, and never lit anything).
- New: **Record walkthrough video (with sound)** in the Shapes panel. Real time, so it takes as long as the camera move. The frame-by-frame PNG render still has no sound.
- New: **Update this project from a scene file** (Shapes panel). Drop in the file Claude gave back and the project is changed to match, instead of opening a new one. Objects are matched by their saved id (or by name and kind if the file has none). You get a list first (changed, new, not in the file) and press Apply; pictures, videos and sounds are kept, and it can be undone. Splats and imported models are never removed. The scene file now also names each projector's and speaker's media file, so the app can say what is missing.
- New: **kit list** (Shapes panel). Lists every projector (throw ratio, picture size, brightness, angle), speaker, camera and light as plain text to copy or save as .txt.
- New: **projector models.** A scene file can carry a `kit` of projector models (name, lens range, lumens, native resolution). Pick one on the projector: brightness and picture shape follow it, the throw ratio is held inside its lens range, and the coverage note and kit list say whether the scene fits.
- New: **job folder.** A Pre-viz project kept in your project folder (a Dropbox folder works) is its own job folder. Scene files, walk-arounds, .glb files, kit lists and walkthrough videos are still downloaded, and a copy also goes into its `exports` folder. `job-notes.md` in the same folder holds the kit list, the media, and a log of exports and updates from file, and is refreshed each time. "Copy job notes" works without a folder.
- Not done yet: nothing planned in pre-viz except the final checks.

## Version 060
- New: **Alt + drag duplicates**. In the viewport, hold Alt and drag a Move, Rotate or Scale handle: a copy is left where the object was and you carry on dragging the new one. In the Objects list, hold Alt and drag a row: the copy lands where you drop it. Undo removes the copy.
- Duplicate (right-click in the list) now works on lights, cameras and 3D models too, not only splats. Animation keys are not copied.

## Version 059
- Changed: while looking through a camera, **Alt + mouse wheel** changes its focus distance, and the plain wheel moves the view again.
- Fixed: the focus distance slider and box now follow the wheel on the Depth of field page (before, only the Camera page updated).
- Moved: the **Focus distance** slider is now at the top of the camera's Depth of field page. Its range goes up to 50.

## Version 058
- Fixed: image to splat set up failed on a PC with Python 3.15, because PyTorch has no downloads for it yet (the error log showed "No matching distribution found for torch"). Set up now looks for Python 3.12 first, then 3.11, 3.13, 3.10, and never uses a newer one. If only a newer Python is installed it says so and tells you to install Python 3.12 from python.org (it can sit next to the newer one).
- Error log lines are no longer split in the middle of a word.

## Version 057
- New (Windows app only, beta): **Photo to splat (AI)** in the Add page. Pick one photo and an AI model (TripoSplat, MIT licence) makes a 3D splat from it on your NVIDIA graphics card. Nothing leaves your PC. The back and hidden sides are invented by the AI, so it is a guess, not a scan.
- First use needs a one-time **Set up** (about 8 GB, 10 to 30 minutes): a private Python environment, PyTorch and the model files. You need Python 3.10 or newer from python.org and an NVIDIA graphics card. Detail choice: 32k to 262k splats. Cancel stops it.
- **Error log:** every step and every error (with the full Python traceback) is written to `image-to-splat.log` in the app's data folder. The "Open error log" button in the Add page and on the error message opens it. If something goes wrong, send that file.
- Not checked on a real graphics card yet: the tests use a stand-in model. Whether the model runs in 8 GB, how long it takes, which way up the result lands, and how good it looks are unknown until it is tried.
- The web and phone versions are unchanged: this needs the Windows app (the desktop wrapper changed, so it comes as a new app version).

## Version 056
- One focus control. The separate Focus point slider is gone: the sharp plane is the camera's focus distance (wheel, slider and Pick focus point all set it, and it is keyframed). Old projects fold their focus point into each camera's focus distance.

## Version 055
- Fixed: in a project saved to a folder, undoing the delete of a splat (or a merge) could not bring it back, because its file had already been removed from the folder. The bytes are now kept in memory first, and saving waits for that.

## Version 054
- Depth of field "Focus point" slider now goes from -200% to +200%, so the sharp plane can sit well in front of or behind the subject.

## Version 053
- Windows app: the File / View / Help bar is always showing. Tapping Alt no longer pops it open or grabs the keyboard, so Alt + wheel works.

## Version 052
- The wheel focus now keys the focus distance: with the timeline open (or if the camera already animates it) each wheel move writes a key at the playhead.
- Alt + wheel while looking through a camera moves the camera, as the wheel used to.

## Version 051
- The mouse wheel changes focus distance in much smaller steps. New "Wheel focus speed" slider in the camera's Depth of field section (Shift faster, Ctrl finer still).

## Version 050
- Menus rebuilt. The left rail has four buttons: Add, Look, Scene, File. Each opens one page at the top right. Look is the scene's picture (colour, look, lens, depth and effects). Scene is lighting, display, free view and grids.
- Click anything in the Objects list or in the view and its own page opens: splat, model, light or camera, with only that object's settings. A splat page has Transform, Object look, Crop, Select and Orient.
- Opening or closing a page never changes what is selected, and nothing gets selected for you. The X button, the active rail button and the same number key all close a page. Escape deselects first, then closes. Number keys are now 1 to 4.
- Depth of field belongs to the camera. Each camera has its own blur, focus point, sharp zone and tilt-shift on its page. It shows when you look through that camera and in video and images made with it. The free view has none. Old projects copy the scene's blur onto every camera, keys included.
- While looking through a camera, the mouse wheel changes the focus distance instead of moving the camera (Shift faster, Ctrl finer). A small readout shows the distance. Focus distance also sets the window that depth fog and slice use, so those move with it.
- Pick focus point needs the camera view.

## Version 049
- Speed: while you drag, orbit, use the wheel or play a preview, the viewer can draw at a lower resolution (auto: only when frames are slow). It goes back to full size the moment you stop. Renders, recordings and exports are never lowered.
- Speed: depth-of-field blur is much cheaper while you move. Blurred splats are thinned out during motion only; a still frame is identical to before. Strength (gentle, balanced, strong) and an "always" option are in the debug screen.
- Speed: faint splats are drawn smaller. Same picture, fewer pixels.
- New debug screen (press the ` key, or View > Debug screen): frame times and a graph, GPU time where the browser allows it, per-object splat counts, sorting, effect settings that differ from default, memory, device, recent errors, and a plain "what is probably costing" list. Freeze it to take a screenshot, or Copy report. It also has a Bench switch (redraw nonstop, to measure real fps) and switches for each speed change.

## Version 048
- Messages are small and sit in the bottom-left corner (top-left on a phone). They fade after a few seconds, click to dismiss. Messages now also show on the Home screen, where they never appeared before.
- Gizmo: a Move / Rotate / Scale button next to the camera button, and the T key cycles the same way. V (rotate) and B (scale) still work. W is now only for flying the view.
- Save indicator: a small dot on the save button shows waiting, saving, or a problem. If the project folder disconnects, a warning bar appears with a Reconnect button.
- Deleting a project from Home now happens at once with an Undo button for a few seconds, instead of a confirm box.
- Splatbox remembers the menu and section you had open, and the timeline, and opens them again next time.
- Press / to jump to the settings search. Number boxes accept simple maths (2+3, 50x2, 10/4). Double-click an object slider (camera lens, focus distance, light, crop) to put it back to its default.
- Tiny buttons have bigger invisible hit areas. Keyboard focus is always visible.
- New Aa button on Home (and in the View menu): Calm motion (no animations or view glide), Larger text in menus, Easier-to-read font. Saved on this device.

## Version 047
- New look. Warm graphite with a verdigris accent; amber is only for keyframes and lights. Inter for the interface, JetBrains Mono for numbers. Flat controls, no gradients or glow, tighter rows.
- Desktop: a solid top bar, a slim icon rail (names show on hover), thin sliders with a filled track and a typed value box, and a flatter Objects window.
- Light colour is a small swatch with its hex code instead of a full-width bar.
- Timeline toolbar is two compact single rows instead of wrapping onto three; Close is a small cross at the top right.
- Home: a clear "New project" button and a larger page title.
- Phone: same colours, bottom sheet with rounded top corners and labelled tabs.

## Version 046
- The right side is always split: settings on top, the Objects window permanently below. Object lists and cards are gone from the menus. Each Objects row has a delete cross and a diamond that keys every animatable setting of that object (click again when filled to remove them).
- Lighting: spot lights (cone angle, edge softness), range and falloff for point and spot lights, up to 8 lights, a distinct shape for each type in the view (sun rays and arrow, point light reach sphere, spot cone), and a per-light Side shading mode: Surface, or Gradient (darkens the side of the object away from the light, with strength and softness).
- Look through camera: a button at the top of the view whenever there is a camera. It uses the camera you used last.
- Reopening a project puts the free view where the camera is.
- Space plays and pauses from the timeline too (it was toggling twice).
- New Auto button in the timeline: one flowing curve through the keys, so motion carries through keyframes without pausing. Works on the selected keys, or all keys if none are selected.
- Fixed: "Show the focus zone in green" works again (and in Fast preview). It is hidden in final renders.
- G now hides grids and axes too.
- Compact menus: one line per slider with a typed value box, smaller buttons. Every number box can be dragged like a slider (Shift for fine steps). Camera focus distance is now a slider.
- Hover tips: the help text under settings and a short tip on every button now show when you hover.

## Version 045
- Fixed: the project folder no longer disconnects over a passing hiccup. Failed folder writes are retried, and the folder only locks when access is genuinely gone. When it does lock, Splatbox reconnects in the background by itself.
- Inbox: a finished photo scan is kept in memory while the save retries (about 5 minutes), so a folder blip never makes it train again. The inbox ignores a folder drop-out shorter than a minute, and if the folder stays down it waits and finishes the save by itself when the folder is back.

## Version 044
- G now hides everything you would not want in a render: gizmos, selection boxes, camera markers and light markers.

## Version 043
- Fixed: projects saved in the old Clean view reopened stuck there, with no gizmos, no boxes, no moving splats and G doing nothing. Projects now always open in the workspace.
- G now works from anywhere: it switches back to the workspace and toggles gizmos.
- Fixed: an autosave while a project was still loading could wipe its saved camera view.

## Version 042
- Hide all menus now hides the timeline too, and the "Show interface" button is gone. Press H or Esc to bring everything back.
- Gizmos are always on when you open Splatbox. Pressing G hides them for that session only (it used to be remembered, which could leave them hidden with no sign of why). A message now tells you when they are hidden and that G brings them back.

## Version 041
- The Workspace / Clean view buttons are replaced by a View menu: Gizmos and selection boxes, Grids and axes, Camera and light markers, Fast preview, Look through the camera, Hide all menus. Your choices are remembered.
- Press G to show or hide the gizmos. Move is now W (rotate V, scale B are unchanged).
- Fixed depth of field in the workspace: the focus reference now matches between the picture and the focus picker, and looking through a camera uses that camera's focus point.
- Windows app: fixed a crash on launch ("Cannot find module './inbox'") caused by the installer leaving out the inbox file. If you were hit by it, reinstall once from the latest release.

## Version 040
- Film grain is rebuilt: it moves every frame, stays the same size when you resize, and has Softness, Colour and Rate sliders. Exports get new grain on each frame.
- Sliders now go much further. Click the number beside any slider and type a value (exposure, grain, fog, field of view and more accept far more than the slider shows). Double-click a slider to reset it. Hold Shift while dragging for fine steps. Field of view goes from 4 to 170 degrees and shows the lens in mm.
- Depth of field has its own menu: near and far blur, falloff softness, a tilt-shift band with angle, position and blur, a Show focus zone tint, and a Pick focus tool: click the splat in the view to focus there.
- Edit and Render are one workspace now. Depth blur, fog, light, effects and grain show while you work. Fast preview strips the heavy ones when you want smooth movement, and Clean view hides gizmos and grids.
- Five menu groups (Object, Scene, Camera, Image, Output) with fold-open sections, a search box, number keys 1 to 5, and a per-section reset. The side panel and timeline can be resized, and the viewport makes room instead of being covered.
- New Objects window under the view: eye, lock, rename (double-click), reorder (drag), right-click for Duplicate, Rename and Delete.
- Each splat can have its own look (Object > Object look): colour, splat size, opacity, light response, fog, slice, dissolve, scatter, pulse and blur. Anything you don't change follows the scene, so old projects look the same. All of it can be keyframed.
- Merge: Ctrl or Shift click splats in the Objects window, then Merge. Moves, crops, masks and each splat's own colour are baked into one splat. Duplicate copies a splat with its look.
- Undo and redo now cover almost everything: settings, moves, scale, visibility, lights, cameras, adds, deletes, merges and effects. There is a History panel (Output > History) where you can click any step to go back to it. Ctrl+Z and Ctrl+Shift+Z work anywhere in the editor.
- Saved projects keep working. Splat DOF is a soft Gaussian blur, so there are no bokeh shapes.

## Version 039
- Inbox (Windows app): choose a watch folder, for example inside Dropbox, and every sub-folder of photos you drop in becomes a splat project. Scans run one at a time, in the order they arrived.
- Each finished scan is saved as a new project in your project folder (the splat only: your photos are never copied, moved or changed). A repeated name becomes "name 2", never an overwrite.
- It never starts on a half-synced folder: a set has to be unchanged for 3 minutes and its photos readable. Dropbox temp files, conflicted copies, folders starting with _ or . and non-photo files are ignored.
- Add [high] (or draft, fast, balanced, ultra) to the end of a folder name to pick the quality for that set. The default is in the Inbox panel on the home screen.
- Progress for each set is written to STATUS.txt inside its folder (Waiting, Queued 2nd in line, Training 45%, Done) so you can read it from the Dropbox app on your phone. A set that can't be solved gets FAILED.txt with the reason, and the queue carries on. Windows also shows a notification.
- Safe against crashes: the queue is saved to disk, an interrupted set restarts from the beginning, and a set that keeps crashing the app is given up on after 3 tries. Lose the queue file and finished folders are still recognised from their STATUS.txt.
- Delete STATUS.txt in a folder to run it again. Adding photos to a failed folder also tries it again.
- Windows is kept awake while a set runs, free disk space is checked first, and closing the window mid-scan asks before quitting. Optional: start Splatbox with Windows, minimised.
- If your project folder isn't connected (or the app can't write to it) the inbox pauses and keeps the queue, instead of failing the sets.

## Version 038
- Play now starts from the playhead instead of always from the start. If the playhead is at the end (or outside the preview range) it starts over.

## Version 037
- Timeline layout: two tidy rows. Top row has transport (start, previous key, Play, next key, end, Once/Loop/Bounce), the time, Length, and the range and marker buttons. Second row has keying, easing, copy/paste and the view buttons.
- Stretch keys: select two or more keys and drag the handles at either end of the orange band in the ruler. The keys squeeze or stretch to fit instead of moving.
- Change the Length (seconds or frames, or the Length slider in the Camera menu) and every key, marker and range is scaled to fit. Untick "Stretch keys" to leave them alone. Undo restores both.
- Keys: J/K or Up/Down jump between keys, Home/End go to the start and end, F fits, Shift+F frames the selected keys, Tab swaps Dope sheet and Curves, 1 to 6 set the easing, Ctrl+C / Ctrl+V / Ctrl+D copy, paste and duplicate keys.
- Preview range: I and O set it, Play then loops just that part. Loop button cycles Once, Loop and Bounce.
- Markers: M adds or removes one at the playhead, , and . jump between them. Snap (on by default) pulls the playhead and dragged keys to markers, the range and the playhead.
- Row buttons: M mutes a row, L locks it. Muted rows stop driving their setting; locked rows can't be edited.

## Version 036
- SHARP is removed. Apple's licence only allows personal, non-commercial use, so it doesn't belong in an app used for client work. The "One photo to 3D" card (photo plus optional depth map) stays.
- The Windows app no longer carries the AI runtime, so the installer is smaller. If you already downloaded the 1.3 GB SHARP model, it's in the app's data folder (%APPDATA%\Splatbox\sharp) and you can delete it.

## Version 035
- Photo scans: two new quality levels, Draft (quick check, a few minutes) and Ultra (slowest, best detail).
- Blurry photos are spotted before solving and left out, as long as enough sharp ones remain. The training screen says which ones.
- Stray floating splats are masked automatically after a scan (switch on the training screen). Undo brings them back.
- "Solved X of Y photos" now names the photos that couldn't be placed.
- Uses up to 12 CPU cores for the photo-matching step.

## Version 034
- The app now says which one you're in: "Splatbox Desktop" in the Windows app, "Splatbox Web" in the browser, next to the version number and in the window title.

## Version 033
- SHARP (desktop app only): turn one photo into a real 3D scene with Apple's SHARP model. Add it from the Add panel. The 1.3 GB model downloads once, the first time you use it, and then everything runs on your PC. No photo ever leaves it.
- It uses your graphics card when it can (DirectML), otherwise the CPU, which is slower and wants about 8 GB of free memory.
- Personal, non-commercial use only, because that is what Apple's licence for the model allows.
- The web version doesn't have this; its one-photo option still works from a photo and an optional depth map.

## Version 032
- TouchDesigner export (Capture panel): camera path (json, csv, chan), 16-bit depth PNG per frame, optional colour frames and a point cloud .ply, all in one zip with a README.
- SPZ: import .spz files (versions 2 and 3, also by drag and drop) and export the whole scene as .spz, about 10 times smaller than .ply.
- Splat effects: Dissolve, Scatter and Pulse (Depth panel). All can be keyframed on the timeline. They show in Render mode, video and images.
- Presets now travel inside "Back up everything", and can be exported and imported on their own.
- After solving cameras for a photo scan, the app says "Solved X of Y photos".
- One photo to 3D: add a photo (and a depth map if you have one, white = near) to get a 3D splat card.
- Big scenes sort in a background thread, so orbiting stays smooth. Renders are unchanged.

## Version 031
- Desktop app: render straight to ProRes 4444 (with transparency), ProRes 422 HQ, DNxHR HQX or MP4 (H.264). Pick it under Output in the Capture panel; PNG zip is still there.
- ffmpeg is bundled inside the app, so there is nothing to install. It encodes frame by frame as the render runs, and asks where to save first.
- Only ProRes 4444 keeps a transparent background; the others say so instead of rendering a wrong result.
- Web version unchanged (PNG zip only).

## Version 030
- Windows desktop app (Electron). Same app, installed per-user, runs offline.
- Updates itself in place from GitHub Releases: checks on launch and every 4 hours, then offers "Restart now". One install, no pile of exes.
- GitHub builds the installer automatically when a new version is pushed.
- Web version unchanged.

## Version 029
- New: frame-exact render. Capture tool > Render PNG sequence steps the animation one frame at a time (timeline keys, or the move preset) and gives you numbered PNGs in a zip, the same on any computer. Pick the frame rate (24, 25, 30, 60). A progress card with Cancel (or Esc) shows while it runs.
- New: render size. This view, 720p, 1080p, 1440p, 4K, Square or Vertical, for sequences and for Save image.
- New: transparent background. Tick it for PNGs with a real alpha channel (stills and sequences). It skips lens and look effects (vignette, grain, distortion, LUT).
- Every render re-sorts the splats for each frame, so frames never show stale ordering.

## Version 028
- New: Curves tab in the timeline dock. It plots the selected row's values over time. Select a key to get Bezier handles for the segments on either side, and drag them to shape the easing. Ease in, Ease out and In-out presets; Smooth, Linear and Step still work. Dragging a key up or down in Curves changes its value (single-value rows).
- Drag in empty space in the timeline to box-select keys (Shift adds). Clicking empty space no longer moves the playhead; only the ruler along the top does.
- Double-click a row name to open that property's menu (and select its object).
- Curve shapes are saved with the project.

## Version 027
- Keyframe diamonds next to everything you can animate (colour, depth and lens sliders; position, rotation and scale; camera lens and focus distance; light intensity; crop box; the eye toggle in object lists). Grey = not animated, orange outline = animated, filled = a key at the playhead. Click to key, click a filled one to remove.
- Auto-key: change something that already has keys, at a new time, and a key is written there. Works for sliders, number boxes, the gizmo and flying an animated camera. A drag is one Ctrl+Z step.
- Timeline: click a row in the list to select it, then Key it keys that row at the playhead (the track picker still works for adding new ones).
- Deleting a key now lets the value follow the timeline instead of snapping back.
- Diamonds are hidden on phones (view and play only).

## Version 026
- New: timeline dock. Tap the timeline button (top bar, desktop only) for a dope sheet along the bottom of the view. Closed by default.
- One row per animated property, a diamond per key. Click the ruler or drag to scrub, drag diamonds to retime them, Shift-click to pick several, Delete removes keys.
- Double-click a row to add a key. "Add a track" lists everything that can be keyed. Smooth, Linear and Step set how a key blends into the next.
- Ctrl+wheel zooms time, Shift+wheel pans, Fit shows the whole length. Length of the animation can be set in the dock. Left/Right arrows step one frame, Space plays.
- Everything is undoable. Phones stay view and play only.

## Version 025
- New: timeline engine. Camera position, rotation, lens and focus distance, object transforms and visibility, light intensity, crop boxes and the colour/lens/depth settings can all hold keyframes.
- Keys are saved in the project (format 5; older projects upgrade by themselves) and can be undone with Ctrl+Z.
- Camera tool: a time slider, "Key camera here", and "Turn the move into keys", which converts Orbit, Push in and the other moves into editable camera keys.
- Play follows the keys when a project has any, and uses the old move presets when it has none.
- The full timeline panel (dope sheet, then curves) comes next.

## Version 024
- Fixed: Backspace/Delete in the Select tool no longer removes the whole splat object; it only deletes the selected splats.
- Removing an object (Delete with no tool open) can now be undone with Ctrl+Z.

## Version 023
- New Select tool (left rail, between Crop and Orient). Select splats with Brush, Box, Lasso or Sphere. Shift adds, Alt removes, right-drag still moves the view.
- Delete selected, Keep only selected, Invert, Select all, Clear, and Bring deleted back. Deleting never changes your splat file: it is a mask that is saved with the project and left out of exports.
- Undo and redo (Ctrl+Z, Ctrl+Shift+Z or Ctrl+Y, and buttons in the Select panel) for every selection and delete.
- Clean floaters: "Find floaters" selects stray splats floating away from the main body; check them, then Delete.
- Project format 4 (older projects open as before).

## Version 022
- Renaming a project now renames its folder too (the new folder is written, then the old one removed). It waits until you stop typing in the name box.

## Version 021
- Project folders (PC/Mac Chrome or Edge): on the home screen choose a project folder, e.g. inside Dropbox. Each project becomes a sub-folder with project.json, its splat/model files and a thumbnail. Saving overwrites it; opening reads from it.
- The browser keeps a mirror copy, but the folder always wins when it is available. If the folder can't be reached, work keeps saving to the browser and the home screen offers Reconnect.
- "Move N browser projects into folder" copies existing projects over; nothing is deleted from the browser.
- A small lock note warns if another computer had the project open in the last 10 minutes.
- Unreadable or half-synced projects show their own card instead of breaking the list.
- Phone/Safari/Firefox behave as before (browser storage only).

## Version 020 (BETA)
- Presets: File menu > Presets. Save all settings, looks and your imported LUT under a name, apply them in any project. Kept on this device (not in backup files yet).

## Version 019
- Backup: export one project or all projects to a `.splatbox` file; import adds copies (never overwrites).
- Every project now carries a format number. Old projects are upgraded when opened; projects from a newer app are refused, not damaged.
- Beta link with its own separate storage, so testing can't touch real projects.
- Tests now live in the repo (`python3 tests/run.py`), including a save round-trip guard.

## Version 018
- Save project button (top bar, File menu, Ctrl+S). Projects reopen exactly as left: view, mode, cameras, effects.

## Version 017
- Fixed inverted left-drag look in free fly.

## Version 016
- Free-fly viewport by default. Placeable cameras (look through, leave, place at view). Depth effects anchored to the camera focus point. Better sorting where splat objects overlap.

## Version 015
- Empty-space projects, Edit/Render modes, regrouped menus, lens fix.

## Version 014
- Multi-object scenes (extra splats, 3D models, sun/point lights), outliner, gizmo, 3D box crop, relighting, scene export.

## Version 013
- Auto-level scans, lens effects, looks + .cube LUT import, XYZ grids, DoF sharp zone, hide GUI.

## Versions 001-012
- See git log (`git log --oneline`). Early PWA, AI depth, true Gaussian splat rendering, desktop controls.
