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



#----------------------------------------------- Create side bar -----------------------------------------------#

# read data from file excel
korea = pd.read_excel(r"C:\Users\lephucchi\Downloads\exercise2 (2)\exercise2\Korea_processed.xlsx")
# create a button in the side bar to choose the stock to show
st.sidebar.title('Choose the stock to display')
# Create a button to choose the exchange to show
exchange = st.sidebar.selectbox("Choose the exchange", korea['Exchange'].unique())
# Create a button to choose the stock id to show from the exchange
stock_id = st.sidebar.selectbox("Choose the stock_id", korea[korea['Exchange'] == exchange ]['Symbol'].str.split(':').str[-1])
# file_name_input is "RIC" column in the excel file + ".txt"
file_name_input = korea[korea['Symbol'].str.split(':').str[-1] == stock_id]['RIC'].iloc[0].split('.')[0] + ".txt"





#----------------------------------------------- Read data -----------------------------------------------#

file_path = r"C:\Users\lephucchi\Downloads\exercise2 (2)\exercise2\processed"

from readdata import read_data
df = read_data(file_path, file_name_input)
st.write(df)

# Convert 'Date' column to datetime
df['Date'] = pd.to_datetime(df['Date'])


from readdata import calculate_rsi, calculate_mfi, calculate_macd

#---------RSI, MFI
# Tính RSI và MFI cho dữ liệu
df = calculate_rsi(df)
df = calculate_mfi(df)

df= calculate_macd(df)

#----------------------------------------------- Add Year Filter -----------------------------------------------#

# Lấy toàn bộ năm trong dữ liệu gốc (không lọc)
min_year = int(df['Date'].dt.year.min())  # Năm nhỏ nhất trong toàn bộ dữ liệu
max_year = int(df['Date'].dt.year.max())  # Năm lớn nhất trong toàn bộ dữ liệu

# Thêm thanh chọn năm
start_year, end_year = st.sidebar.slider(
    "Select the year range",
    min_value=min_year,
    max_value=max_year,
    value=(2010, 2020)  # Khoảng năm mặc định
)

# Lọc dữ liệu dựa trên khoảng năm đã chọn
filtered_df = df[(df['Date'].dt.year >= start_year) & (df['Date'].dt.year <= end_year)]

# Hiển thị dữ liệu đã lọc
st.write("Filtered data:", filtered_df)

#----------------------------------------------- Create a button to choose the plot type -----------------------------------------------#

plot_type = st.sidebar.selectbox("Choose the plot type", ["Candlestick", "Line", "OHLC"])
# Lựa chọn các chỉ báo
indicators = st.sidebar.multiselect("Select Indicators", ["MA", "BB", "RSI", "MACD", "MFI"])

#----------------------------------------------- Plot chart (updated with filtered data) -----------------------------------------------#

from drawchart import plot_candlestick, plot_line, plot_ohlc, add_indicators

#----------------------------------------------- Thêm các chỉ báo -----------------------------------------------#

#----------------------------------------------- Thêm các chỉ báo -----------------------------------------------#

from drawchart import add_indicators

# Thêm các chỉ báo vào dữ liệu đã lọc
filtered_df = add_indicators(filtered_df)
# Trong demo.py
# Lấy dữ liệu vào filtered_df
from readdata import calculate_macd
filtered_df = calculate_macd(filtered_df)  # Tính toán MACD

#----------------------------------------------- Plot chart -----------------------------------------------#
from drawchart import plot_candlestick, plot_line, plot_ohlc, plot_macd, plot_rsi, plot_mfi

if plot_type == "Candlestick":
    fig = plot_candlestick(filtered_df, indicators)
elif plot_type == "Line":
    fig = plot_line(filtered_df, indicators)
elif plot_type == "OHLC":
    fig = plot_ohlc(filtered_df, indicators)

# Hiển thị biểu đồ
st.plotly_chart(fig)

# Kiểm tra nếu người dùng chọn MACD
if 'MACD' in indicators:
    macd_fig = plot_macd(filtered_df)
    st.plotly_chart(macd_fig)


# Kiểm tra nếu người dùng chọn RSI
if 'RSI' in indicators:
    rsi_fig = plot_rsi(filtered_df)
    st.plotly_chart(rsi_fig)

# Kiểm tra nếu người dùng chọn MFI
if 'MFI' in indicators:
    mfi_fig = plot_mfi(filtered_df)
    st.plotly_chart(mfi_fig)



