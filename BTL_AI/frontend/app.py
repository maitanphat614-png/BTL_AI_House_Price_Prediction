import streamlit as st
import requests
import pandas as pd

# Địa chỉ API của Backend (chạy trong mạng Docker hoặc local)
API_URL = "http://backend:8000"

st.set_page_config(page_title="Hệ thống dự đoán giá nhà", layout="wide")
st.sidebar.title("🧭 Menu Chức Năng")
choice = st.sidebar.radio("Chọn màn hình:", [
    "1. Trang chủ / Dashboard", 
    "2. Màn hình dự đoán", 
    "3. Thông tin Model", 
    "4. Lịch sử hệ thống", 
    "5. Dự đoán hàng loạt (Batch)"
])[cite: 1]

# ----------------- MÀN HÌNH 1: DASHBOARD -----------------[cite: 1]
if choice == "1. Trang chủ / Dashboard":
    st.title("🏠 Hệ Thống Trí Tuệ Nhân Tạo Dự Đoán Giá Nhà 🏢")
    st.markdown("Chào mừng thầy cô và các bạn đến với ứng dụng dự đoán bất động sản ứng dụng thuật toán Machine Learning (Đề tài 14)[cite: 1].")
    
    # Thử gọi API kiểm tra hệ thống
    try:
        health = requests.get(f"{API_URL}/health").json()
        st.success(f"Trạng thái hệ thống: {health['status'].upper()} | Mô hình: Đang hoạt động")
    except:
        st.error("Không thể kết nối đến Backend Server.")

# ----------------- MÀN HÌNH 2: DỰ ĐOÁN ĐƠN LẺ -----------------[cite: 1]
elif choice == "2. Màn hình dự đoán":
    st.title("🔮 Dự Đoán Giá Nhà Thật")
    st.subheader("Nhập các thông số kỹ thuật của khu vực:")
    
    col1, col2 = st.columns(2)
    with col1:
        med_inc = st.number_input("Thu nhập trung bình khu vực (MedInc - x10k USD)", value=3.5)
        house_age = st.number_input("Tuổi thọ trung bình nhà (HouseAge)", value=15.0)
        ave_rooms = st.number_input("Số phòng trung bình (AveRooms)", value=5.0)
        ave_bedrms = st.number_input("Số phòng ngủ trung bình (AveBedrms)", value=1.0)
    with col2:
        population = st.number_input("Dân số khu vực (Population)", value=1200.0)
        ave_occup = st.number_input("Số nhân khẩu trung bình/hộ (AveOccup)", value=3.0)
        latitude = st.number_input("Vĩ độ (Latitude)", value=34.2)
        longitude = st.number_input("Kinh độ (Longitude)", value=-118.4)

    if st.button("🚀 Thực hiện dự đoán giá nhà"):
        payload = {
            "MedInc": med_inc, "HouseAge": house_age, "AveRooms": ave_rooms,
            "AveBedrms": ave_bedrms, "Population": population, "AveOccup": ave_occup,
            "Latitude": latitude, "Longitude": longitude
        }
        res = requests.post(f"{API_URL}/predict", json=payload)
        if res.status_code == 200:
            price = res.json()["predicted_price"]
            # Chức năng nghiệp vụ: Hiện kết quả rõ ràng[cite: 1]
            st.metric(label="Giá nhà dự kiến được tính toán:", value=f"${price * 100:.2f}K USD")
        else:
            st.error("Có lỗi xảy ra khi gọi Model.")

# ----------------- MÀN HÌNH 3: THÔNG TIN MODEL -----------------[cite: 1]
elif choice == "3. Thông tin Model":
    st.title("📊 Kiến trúc và Thông tin Mô Hình")
    try:
        info = requests.get(f"{API_URL}/model-info").json()
        st.json(info)
    except:
        st.error("Không lấy được thông tin mô hình.")

# ----------------- MÀN HÌNH 4: LỊCH SỬ HỆ THỐNG -----------------[cite: 1]
elif choice == "4. Lịch sử hệ thống":
    st.title("📜 Nhật Ký / Lịch Sử Dự Đoán Hệ Thống")[cite: 1]
    try:
        history_data = requests.get(f"{API_URL}/history?limit=10").json()
        if history_data:
            df = pd.DataFrame(history_data)
            st.dataframe(df)
        else:
            st.info("Chưa có lịch sử dự đoán nào được thực hiện.")
    except Exception as e:
        st.error(f"Lỗi: {e}")

# ----------------- MÀN HÌNH 5: DỰ ĐOÁN HÀNG LOẠT -----------------[cite: 1]
elif choice == "5. Dự đoán hàng loạt (Batch)":
    st.title("📁 Dự đoán giá nhà hàng loạt qua tệp CSV")[cite: 1]
    uploaded_file = st.file_uploader("Tải lên file CSV chứa dữ liệu (Đảm bảo đủ 8 cột đặc trưng)", type=["csv"])
    
    if uploaded_file is not None:
        df_input = pd.read_csv(uploaded_file)
        st.write("Dữ liệu đầu vào nhận diện:", df_input.head())
        
        if st.button("⚡ Chạy dự đoán hàng loạt"):
            # Chuyển dataframe thành format JSON chuẩn của API
            records = df_input.to_dict(orient="records")
            res = requests.post(f"{API_URL}/predict-batch", json={"inputs": records})
            
            if res.status_code == 200:
                predictions = res.json()["predictions"]
                df_input["Giá dự đoán ($)"] = predictions
                st.success("Dự đoán hoàn tất thành công!")
                st.dataframe(df_input)
                
                # Nghiệp vụ: Cho phép xuất ngược lại file CSV[cite: 1]
                csv_data = df_input.to_csv(index=False).encode('utf-8')
                st.download_button("📥 Tải về file kết quả (.CSV)", data=csv_data, file_name="predicted_house_prices.csv", mime="text/csv")[cite: 1]