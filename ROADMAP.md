# Roadmap

## Now (access-first quality)
- [x] Universal launcher (`launch_vortexa.py`) — not Termux-bound  
- [x] Dual-arm / multi-chain assembly + real material & EE mutation  
- [x] Export evidence pack (URDF/MJCF/USD/ROS2/BOM)  
- [ ] Viewport pick + full edit inspector (pro authoring)  
- [ ] Import URDF UI complete  
- [ ] Desktop release artifacts green on CI for Win/Linux/macOS  

## Next
- Denser TexaKit (actuators, sections) with real attach semantics  
- Optional MuJoCo/check_urdf oracles in CI (when runners allow)  
- Offline curriculum pack for universities  

## Non-goals
- Replacing SolidWorks / Onshape / Isaac as full CAD or training stack  
- Claiming physics certification from structural scores alone  

# Roadmap

## Done foundation (v3.7–v3.9)

- [x] Platform thesis + support matrix + Africa/on-the-go deployment docs
- [x] Canonical structural validation
- [x] URDF / MJCF / USD evidence reports
- [x] Equivalence (URDF mass/limits/FK + MJCF mass) + CI gate
- [x] ROS 2 description package (honest scope)
- [x] Physical materials + BOM + fabrication brief
- [x] Release evidence pack (`release_pack` action)
- [x] Localhost-first bridge + session token for protected actions

## Now (v3.9.x) — Close the loop for makers

- [x] Release pack on disk (MANIFEST + all reports)
- [ ] Per-link material picker in UI (API ready via topology.material)
- [ ] Attach desktop zips to GitHub Releases automatically
- [ ] texup reads VERSION for cache-bust query (done in 3.9.1)

## Next — Depth

- [ ] Formal branched topology schema enforced in all exporters
- [ ] External load checks (optional MuJoCo/check_urdf in CI when available)
- [ ] Trajectory editor polish + CSV already present — document in UI
- [ ] Dual-arm / multi-chain viewport tools

## Later — Platform

- [ ] Capacitor Android APK (UI shell; bridge local or companion)
- [ ] Optional cloud project sync (opt-in only)
- [ ] Plugin API for custom exporters

## Non-goals (explicit)

- Guaranteeing Gazebo/Isaac acceptance without external validation
- Physical motor drivers / safety-rated control
- Full CAD kernel or CUDA/GPU language stack
