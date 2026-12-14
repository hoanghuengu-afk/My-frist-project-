# English Listening Maker – MVP 1.0

## Chức năng hiện có
- Giao diện Windows tiếng Việt.
- Danh sách Task: thêm, xóa, đổi tên và chuyển Task.
- Nhập và chỉnh sửa Instruction và nội dung bài nghe.
- Online TTS qua Edge TTS.
- Offline TTS qua pyttsx3 (giọng hệ thống Windows).
- Chọn một số giọng Edge tiếng Anh Mỹ/Anh/Úc.
- Điều chỉnh tốc độ, số lần đọc nội dung và khoảng nghỉ.
- Lưu/mở dự án `.elm` (JSON).
- Xuất MP3/WAV từng Task hoặc ghép tất cả Task.
- Nghe thử bằng trình phát mặc định của Windows.

## Cài đặt trên Windows
1. Cài Python 3.11 hoặc mới hơn từ python.org. Khi cài, chọn **Add Python to PATH**.
2. Giải nén thư mục phần mềm.
3. Chạy `install_requirements.bat`.
4. Chạy `run.bat`.

## Yêu cầu bổ sung
- Online TTS cần Internet.
- Offline TTS dùng giọng đọc được cài trong Windows thông qua pyttsx3.
- Xuất MP3 và ghép audio cần FFmpeg. Có thể tải FFmpeg, thêm `bin` vào PATH rồi mở lại ứng dụng.
- Nếu máy chưa có FFmpeg, pydub có thể không xuất/ghép MP3 được. Hãy dùng WAV tạm thời hoặc cài FFmpeg.

## Đóng gói EXE
Chạy `build.bat`. File thực thi được tạo trong `dist/EnglishListeningMaker/`.
Bản MVP dùng PyInstaller dạng thư mục để dễ kiểm tra các thư viện và tài nguyên đi kèm.

## Lưu ý về giới hạn MVP
- Phân tích audio mẫu và Voice Cloning chưa được triển khai trong bản đầu tiên.
- Bản hiện tại chưa tự nhận diện người nói trong hội thoại. Có thể nhập văn bản và chọn một giọng đọc cho Task.
- Phần lặp hiện áp dụng cho nội dung bài nghe; Instruction được đọc một lần.
- Chưa có nút nghe thử riêng từng đoạn Instruction/nội dung.
- Chưa có installer dạng Setup.exe. Có thể bổ sung sau khi kiểm thử bản EXE.

## Cấu trúc
- `main.py`: giao diện và điều phối MVP.
- `output/`: thư mục mặc định để lưu file audio.
- `requirements.txt`: thư viện Python.


## Chạy mà không cài Python trên máy sử dụng
Trong gói source có workflow GitHub Actions tại `.github/workflows/build-windows.yml`.
Workflow tạo bản portable Windows x64 trên máy build của GitHub. Python chỉ được cài trên máy build, không cần cài trên máy của người dùng.
Xem `HUONG_DAN_KHONG_CAN_PYTHON.txt` để biết các bước.
