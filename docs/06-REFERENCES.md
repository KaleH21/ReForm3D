# Nguồn kỹ thuật để Agent đối chiếu

Dùng khi lựa chọn và khóa phiên bản. Đây là tài liệu tham khảo, không phải các dịch vụ website cần gọi trong lúc chạy. Ghi lại nguồn và thời điểm đánh giá tại bước 01. Ưu tiên tài liệu đúng bản đã cài.

| Nội dung | Tài liệu | Điểm cần kiểm tra |
|---|---|---|
| Nắn ảnh phẳng | [OpenCV • Geometric transformations](https://docs.opencv.org/4.9.0/dd/d52/tutorial_js_geometric_transformations.html) | Bốn cặp điểm, thứ tự, hướng ma trận |
| Tái tạo nhiều góc | [COLMAP FAQ](https://colmap.github.io/faq.html) và [hướng dẫn](https://colmap.github.io/tutorial.html) | Bước chạy CPU, giới hạn dense stereo và RAM |
| Dựng dày và mesh | [OpenMVS](https://github.com/cdcseacave/openMVS) và [giấy phép](https://github.com/cdcseacave/openMVS/blob/develop/LICENSE) | Thuật toán khả dụng trên CPU và nghĩa vụ phân phối |
| Hình học và trao đổi | [Trimesh](https://trimesh.org/) | GLB tĩnh, vật liệu, kiểm topology |
| Dựng CAD | [CadQuery](https://cadquery.readthedocs.io/en/stable/intro.html) và [nhập xuất](https://cadquery.readthedocs.io/en/latest/importexport.html) | Đơn vị STEP, assembly, tessellation |
| Thiết kế PCB | [KiCad CLI](https://docs.kicad.org/master/en/cli/cli.html) | Lệnh đúng phiên bản và model ngoài |
| Ví dụ biến thể | [ESP32-DevKitC V4](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html) | Pinout, DXF và layout đúng biến thể |
| Avatar | [MPFB](https://static.makehumancommunity.org/mpfb/about.html) và [rig](https://static.makehumancommunity.org/mpfb/docs/characters/rig.html) | Cấu trúc xương, giấy phép mẫu và phiên bản Blender |
| Mốc cơ thể | [MediaPipe Pose](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker) | Mốc ước lượng, thời gian, độ tin cậy và khả năng CPU |
| Xử lý nền | [Blender CLI](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html) | Chế độ nền, cấu hình sạch và tắt auto-execution |
| glTF | [Đặc tả Khronos](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) và [Validator](https://github.com/KhronosGroup/glTF-Validator) | Trục, mét, skin, animation, khả năng kiểm tra offline |
| Xem tăng tốc | [Three.js WebGLRenderer](https://threejs.org/docs/pages/WebGLRenderer.html) và [animation](https://threejs.org/manual/pages/animation-system.html) | Phụ thuộc WebGL và cách kiểm tra clip |
| Giới hạn ảnh đơn | [Wei và cộng sự, CVPR 2019](https://openaccess.thecvf.com/content_CVPR_2019/papers/Wei_Conditional_Single-View_Shape_Generation_for_Multi-View_Stereo_Reconstruction_CVPR_2019_paper.pdf) | Nhiều hình dạng có thể cho cùng hình chiếu |
