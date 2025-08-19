
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import datetime
from PIL import Image
import plotly.express as px
import plotly.graph_objects as go
import plotly.figure_factory as ff
import plotly.io as pio
import os
#candlestick chart :

# Hàm thêm các chỉ báo kỹ thuật vào DataFrame
def add_indicators(df):
    df['MA_10'] = df['Price Close'].rolling(window=10).mean()
    df['MA_20'] = df['Price Close'].rolling(window=20).mean()
    df['MA_50'] = df['Price Close'].rolling(window=50).mean()
    df['MA_100'] = df['Price Close'].rolling(window=100).mean()
    df['MA_200'] = df['Price Close'].rolling(window=200).mean()
    # Bollinger Bands
    df['BB_upper'] = df['MA_20'] + 2 * df['Price Close'].rolling(window=20).std()
    df['BB_lower'] = df['MA_20'] - 2 * df['Price Close'].rolling(window=20).std()

    # RSI (Relative Strength Index)
    delta = df['Price Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))



    # MFI (Money Flow Index)
    typical_price = (df['Price High'] + df['Price Low'] + df['Price Close']) / 3
    money_flow = typical_price * df['Volume']
    positive_flow = (money_flow.where(typical_price > typical_price.shift(1), 0)).rolling(window=14).sum()
    negative_flow = (money_flow.where(typical_price < typical_price.shift(1), 0)).rolling(window=14).sum()
    mfi = 100 - (100 / (1 + positive_flow / negative_flow))
    df['MFI'] = mfi

    return df

# Hàm vẽ biểu đồ Candlestick và thêm chỉ báo
def plot_candlestick(df, selected_indicators):
    """Vẽ biểu đồ nến Candlestick với các chỉ báo kỹ thuật và khối lượng giao dịch."""
    fig = go.Figure()

    # Xác định màu sắc dựa trên xu hướng giá
    colors = df.apply(lambda row: 'green' if row['Price Close'] > row['Price Open'] else 'red', axis=1)

    # Biểu đồ Candlestick
    fig.add_trace(go.Candlestick(
        x=df['Date'],
        open=df['Price Open'],
        high=df['Price High'],
        low=df['Price Low'],
        close=df['Price Close'],
        increasing_line_color='green',
        decreasing_line_color='red',
        name="Candlestick"
    ))

    # Thêm thanh Volume với màu sắc phù hợp
    fig.add_trace(go.Bar(
        x=df['Date'],
        y=df['Volume'],
        name='Volume',
        marker_color=colors,
        opacity=0.3,  # Độ trong suốt để không làm lấn át biểu đồ chính
        yaxis='y2'  # Gắn Volume vào trục phụ
    ))

    # Thêm các chỉ báo kỹ thuật nếu được chọn
    indicators_map = {
        'MA': [('MA_10', 'blue', 'MA 10'), ('MA_20', 'orange', 'MA 20'), ('MA_50', 'green', 'MA 50'), ('MA_100', 'purple', 'MA 100'), ('MA_200', 'red', 'MA 200')],
        'BB': [('BB_upper', 'purple', 'BB Upper'), ('BB_lower', 'purple', 'BB Lower')]
    }

    for indicator in selected_indicators:
        for col, color, name in indicators_map.get(indicator, []):
            fig.add_trace(go.Scatter(
                x=df['Date'], y=df[col], mode='lines', name=name, line=dict(color=color, width=1.5)
            ))

    # Cấu hình biểu đồ
    fig.update_layout(
        title="Candlestick Chart with Indicators and Volume",
        xaxis_title="Date",
        yaxis_title="Price",
        yaxis=dict(title='Price', side='left'),  # Trục chính cho giá
        yaxis2=dict(
            title='Volume',
            overlaying='y',  # Chồng lên trục chính
            side='right',  # Trục phụ nằm bên phải
            range=[0, df['Volume'].max() * 1.2]  # Phạm vi hiển thị của Volume
        ),
        barmode='relative',  # Volume hiển thị độc lập với OHLC
        xaxis_rangeslider_visible=True,  # Ẩn thanh trượt
        height=800  # Chiều cao biểu đồ
    )
    fig.update_layout(
        title="Candlestick Chart with Indicators and Volume",
        xaxis_title="Date",
        yaxis_title="Price",
        yaxis=dict(
            title='Price', 
            side='left',
            range=[0, None]  # Cố định giá trị tối thiểu là 0, giá trị tối đa tự động
        ),
        yaxis2=dict(
            title='Volume',
            overlaying='y',  # Chồng lên trục chính
            side='right',  # Trục phụ nằm bên phải
            range=[0, df['Volume'].max() * 1.2]  # Phạm vi hiển thị của Volume
        ),
        barmode='relative',  # Volume hiển thị độc lập với OHLC
        xaxis_rangeslider_visible=True,  # Ẩn thanh trượt
        height=800  # Chiều cao biểu đồ
    )
    fig.update_layout(
    xaxis_title="Date",
    yaxis_title="Price",
    yaxis=dict(
        title='Price',
        range=[0, None],  # Cố định giá trị tối thiểu
        fixedrange=False  # Cho phép kéo dãn trục giá
    ),
    yaxis2=dict(
        title='Volume',
        overlaying='y',
        side='right'
    ),
    xaxis_rangeslider_visible=True,
    height=800,
    uirevision='price_zoom'  # Giữ trạng thái zoom
)   


    fig.update_layout(
    xaxis_title="Date",
    yaxis_title="Price",
    yaxis=dict(
        title='Price',
        range=[0, None],  # Min=0 để loại bỏ giá âm
        fixedrange=False  # Kéo dãn trục giá
    ),
    yaxis2=dict(
        title='Volume',
        overlaying='y',
        side='right',
        range=[0, df['Volume'].max() * 1.2]
    ),
    xaxis_rangeslider_visible=True,
    height=800,
    uirevision='price_zoom'
)



    return fig


# Hàm vẽ biểu đồ đường (Line chart)
def plot_line(df , selected_indicators):
    """Vẽ biểu đồ đường cho giá đóng cửa."""
    fig = px.line(df, x='Date', y='Price Close', title='Line Chart: Price Over Time')

    # Thêm thanh Volume với màu sắc dựa trên xu hướng giá
    colors = df.apply(lambda row: 'green' if row['Price Close'] > row['Price Open'] else 'red', axis=1)
    fig.add_trace(
        go.Bar(
            x=df['Date'],
            y=df['Volume'],
            name='Volume',
            marker_color=colors,
            opacity=0.3,
            yaxis='y2'
        )
    )


    # Thêm các chỉ báo kỹ thuật nếu được chọn
    indicators_map = {
        'MA': [('MA_10', 'blue', 'MA 10'), ('MA_20', 'orange', 'MA 20'), ('MA_50', 'green', 'MA 50'), ('MA_100', 'purple', 'MA 100'), ('MA_200', 'red', 'MA 200')],
        'BB': [('BB_upper', 'purple', 'BB Upper'), ('BB_lower', 'purple', 'BB Lower')]
    }

    for indicator in selected_indicators:
        for col, color, name in indicators_map.get(indicator, []):
            fig.add_trace(go.Scatter(
                x=df['Date'], y=df[col], mode='lines', name=name, line=dict(color=color, width=1.5)
            ))

    # Cấu hình biểu đồ
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Price",
        yaxis2=dict(
            title='Volume',
            overlaying='y',
            side='right'
        ),
        xaxis_rangeslider_visible=True,
        height=800
        
    )

    return fig

# Hàm vẽ biểu đồ OHLC
def plot_ohlc(df , selected_indicators):
    """Vẽ biểu đồ OHLC với khối lượng giao dịch."""
    # Xác định màu sắc dựa trên xu hướng giá
    colors = df.apply(lambda row: 'green' if row['Price Close'] > row['Price Open'] else 'red', axis=1)

    # Tạo biểu đồ OHLC
    fig = go.Figure()
    fig.add_trace(
        go.Ohlc(
            x=df['Date'],
            open=df['Price Open'],
            high=df['Price High'],
            low=df['Price Low'],
            close=df['Price Close'],
            increasing_line_color='green',
            decreasing_line_color='red',
            name='OHLC'
        )
    )

    # Thêm thanh Volume với màu sắc
    fig.add_trace(
        go.Bar(
            x=df['Date'],
            y=df['Volume'],
            name='Volume',
            marker_color=colors,
            opacity=0.3,
            yaxis='y2'
        )
    )


    # Thêm các chỉ báo kỹ thuật nếu được chọn
    indicators_map = {
        'MA': [('MA_9', 'blue', 'MA 9'), ('MA_20', 'orange', 'MA 20')],
        'BB': [('BB_upper', 'purple', 'BB Upper'), ('BB_lower', 'purple', 'BB Lower')]
    }

    for indicator in selected_indicators:
        for col, color, name in indicators_map.get(indicator, []):
            fig.add_trace(go.Scatter(
                x=df['Date'], y=df[col], mode='lines', name=name, line=dict(color=color, width=1.5)
            ))

    # Cấu hình biểu đồ
    fig.update_layout(
        title='OHLC Chart with Volume',
        xaxis_title='Date',
        yaxis_title='Price',
        yaxis=dict(title='Price', side='left'),
        yaxis2=dict(
            title='Volume',
            overlaying='y',
            side='right',
            range=[0, df['Volume'].max() * 1.2]
        ),
        barmode='relative',
        xaxis_rangeslider_visible=True,
        height=800
    )

    return fig


# Hàm vẽ MACD 
def plot_macd(df):
    """Vẽ biểu đồ MACD."""
    fig = go.Figure()

    # Vẽ MACD
    fig.add_trace(go.Scatter(x=df['Date'], y=df['MACD'], mode='lines', name='MACD', line=dict(color='blue', width=2)))
    fig.add_trace(go.Scatter(x=df['Date'], y=df['MACD_signal'], mode='lines', name='Signal', line=dict(color='orange', width=2)))

    # Vẽ Histogram
    colors = ['green' if val > 0 else 'red' for val in df['MACD_hist']]
    fig.add_trace(go.Bar(x=df['Date'], y=df['MACD_hist'], name='Histogram', marker=dict(color=colors)))

    fig.update_layout(
        title='MACD',
        xaxis_title='Date',
        yaxis_title='Value',
        height=300
    )

    return fig


# Hàm vẽ RSI
def plot_rsi(df):
    """Vẽ biểu đồ RSI (Relative Strength Index)."""
    fig = go.Figure()

    # Vẽ RSI
    fig.add_trace(go.Scatter(x=df['Date'], y=df['RSI'], mode='lines', name='RSI', line=dict(color='green', width=2)))

    # Thêm đường tham chiếu cho vùng quá mua và quá bán
    fig.add_trace(go.Scatter(x=df['Date'], y=[70] * len(df), mode='lines', name='Overbought (70)', line=dict(color='red', dash='dash')))
    fig.add_trace(go.Scatter(x=df['Date'], y=[30] * len(df), mode='lines', name='Oversold (30)', line=dict(color='blue', dash='dash')))

    fig.update_layout(
        title='RSI (Relative Strength Index)',
        xaxis_title='Date',
        yaxis_title='RSI',
        height=300
    )

    return fig

# Hàm vẽ MFI
def plot_mfi(df):
    """Vẽ biểu đồ MFI (Money Flow Index)."""
    fig = go.Figure()

    # Vẽ MFI
    fig.add_trace(go.Scatter(x=df['Date'], y=df['MFI'], mode='lines', name='MFI', line=dict(color='brown', width=2)))

    # Thêm đường tham chiếu cho vùng quá mua và quá bán
    fig.add_trace(go.Scatter(x=df['Date'], y=[80] * len(df), mode='lines', name='Overbought (80)', line=dict(color='red', dash='dash')))
    fig.add_trace(go.Scatter(x=df['Date'], y=[20] * len(df), mode='lines', name='Oversold (20)', line=dict(color='blue', dash='dash')))

    fig.update_layout(
        title='MFI (Money Flow Index)',
        xaxis_title='Date',
        yaxis_title='MFI',
        height=300
    )

    return fig
