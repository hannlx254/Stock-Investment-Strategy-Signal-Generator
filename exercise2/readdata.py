import os
import pandas as pd

# Đường dẫn tới thư mục "Korea"
def read_data(folder_path , file_name_input):
    file_list = [f for f in os.listdir(folder_path) if f.endswith('.txt')]
    # Kiểm tra xem file có tồn tại trong danh sách không
    selected_file = f"{file_name_input}"
    if selected_file in file_list:
        file_path = os.path.join(folder_path, selected_file)
        # Đọc dữ liệu từ file .txt
        try:
            df = pd.read_csv(file_path, sep='\t')  # Ngăn cách bằng tab
            df.columns = ['Date', 'Price Open', 'Price Low', 'Price High', 'Price Close', 'Volume']
            return df
        except Exception as e:
            print("Lỗi khi đọc file:", e)
    else:
        print(f"File {selected_file} không tồn tại trong thư mục.")

def calculate_rsi(data, period=14):
    """
    Tính chỉ số RSI (Relative Strength Index) cho dữ liệu.
    Args:
        data: DataFrame chứa dữ liệu giá.
        period: Chu kỳ tính RSI (mặc định là 14).
    Returns:
        DataFrame với cột 'RSI' được thêm vào.
    """
    delta = data['Price Close'].diff()
    gain = delta.where(delta > 0, 0).rolling(window=period).mean()
    loss = -delta.where(delta < 0, 0).rolling(window=period).mean()
    rs = gain / loss
    data['RSI'] = 100 - (100 / (1 + rs))
    return data


def calculate_mfi(data, period=14):
    """
    Tính chỉ số MFI (Money Flow Index) cho dữ liệu.
    Args:
        data: DataFrame chứa dữ liệu giá và khối lượng.
        period: Chu kỳ tính MFI (mặc định là 14).
    Returns:
        DataFrame với cột 'MFI' được thêm vào.
    """
    # Tính giá điển hình (Typical Price)
    typical_price = (data['Price High'] + data['Price Low'] + data['Price Close']) / 3

    # Tính Money Flow (Dòng tiền)
    money_flow = typical_price * data['Volume']

    # Chia dòng tiền thành dòng tiền dương và âm
    positive_flow = money_flow.where(typical_price.diff() > 0, 0).rolling(window=period).sum()
    negative_flow = money_flow.where(typical_price.diff() < 0, 0).rolling(window=period).sum()

    # Tính MFI
    data['MFI'] = 100 - (100 / (1 + positive_flow / negative_flow))
    return data



def calculate_macd(data, short_window=12, long_window=26, signal_window=9):
    """
    Tính chỉ số MACD cho dữ liệu.
    Args:
        data: DataFrame chứa dữ liệu giá.
        short_window: Chu kỳ ngắn cho MACD (mặc định là 12).
        long_window: Chu kỳ dài cho MACD (mặc định là 26).
        signal_window: Chu kỳ cho đường tín hiệu (mặc định là 9).
    Returns:
        DataFrame với các cột 'MACD', 'MACD_signal' và 'MACD_hist' được thêm vào.
    """
    ema_short = data['Price Close'].ewm(span=short_window, adjust=False).mean()
    ema_long = data['Price Close'].ewm(span=long_window, adjust=False).mean()
    data['MACD'] = ema_short - ema_long
    data['MACD_signal'] = data['MACD'].ewm(span=signal_window, adjust=False).mean()
    data['MACD_hist'] = data['MACD'] - data['MACD_signal']
    return data