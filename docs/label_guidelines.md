# Hướng dẫn gán nhãn cảm xúc (MM102 – PTTM)

Gán **1 nhãn** cho mỗi bình luận vào cột `label` (gõ đúng mã), dựa trên **thái độ người viết thể hiện trong chính bình luận** về phẫu thuật thẩm mỹ / bác sĩ / kết quả / người trong video.

| Mã | Nhãn | Khi nào dùng | Ví dụ |
|---|---|---|---|
| POS | Tích cực | Khen, hài lòng, tin tưởng, cảm ơn, ủng hộ | "t +1 phiếu cho bác sĩ này về độ chất lượng trong tư vấn" · "bác sĩ chia sẻ hay quá ạ" |
| NEG | Tiêu cực | Chê, thất vọng, hối hận, tức giận, mỉa mai, cho rằng đã hỏng/tiền mất tật mang | "Ghê mỡ đâu hút vậy trời. Tiền mất tật mang" |
| ANX | Lo lắng | Sợ, lo, bất an, không chắc về rủi ro/biến chứng/chi phí/kết quả **sắp hoặc có thể xảy ra** | "Sợ quá" · "không biết lỡ hỏng thì sao" |
| NEU | Trung lập / khác | Câu hỏi thông tin, xin địa chỉ/giá, bình luận không có cảm xúc rõ, lạc đề | "Bà làm ở đâu đây" |
| X | Loại bỏ | Không hiểu được, spam, không phải tiếng Việt | – |

## Quy tắc khi phân vân
1. Lo về **tương lai/khả năng** → ANX. Phàn nàn về **điều đã xảy ra** → NEG.
2. Có cả khen lẫn chê → chọn cảm xúc **mạnh/chủ đạo**; ghi chú vào cột `note` nếu khó.
3. Chỉ hỏi giá/địa chỉ/xin tư vấn, không bộc lộ cảm xúc → NEU.
4. Mỉa mai, nói ngược → gán theo ý thật sự (thường NEG).
5. Chỉ đánh giá ngoại hình người trong video (ví dụ "đẹp quá") → POS; chê ngoại hình → NEG.
6. Không bàn bạc với người gán nhãn còn lại trước khi gán xong. Chỉ thảo luận ở bước đối chiếu bất đồng.