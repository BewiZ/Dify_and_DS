def json_to_srt(json_data, output_file):
    """
    将JSON数据转换为SRT字幕格式

    ### Args:
    - json_data: 包含字幕信息的JSON数据
    - output_file: 输出SRT文件路径
    """

    srt_content = []

    # 按contents1, contents2...顺序处理
    for i in range(1, len(json_data) + 1):
        key = f"contents{i}"  # contents1, contents2...
        if key in json_data:
            item = json_data[key]  # 包含"cn"和"time_stamp"
            text = item.get("cn", "")  # 如果键"cn"不存在，将返回空字符串
            time_stamps = item.get("time_stamp", ["00:00:00", "00:00:00"])

            # 格式化时间（转换为SRT格式：00:00:00,000）
            start_time = format_time(time_stamps[0])
            end_time = format_time(time_stamps[1])

            # 构建SRT条目
            srt_content.append(str(i))  # 序号
            srt_content.append(f"{start_time} --> {end_time}")  # 时间轴
            srt_content.append(text)  # 字幕文本
            srt_content.append("")  # 空行分隔

    # 写入文件
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(srt_content))

    print(f"SRT文件已生成: {output_file}")
    return srt_content


def format_time(time_str):
    """
    将时间字符串格式化为SRT格式 (00:00:00,000)

    ### Args:
    - time_str: 时间字符串，如 "00:00:00" 或 "00:00:00.000"

    ### Returns:
    - 格式化后的时间字符串
    """
    # 去除空格
    time_str = time_str.strip()

    # 处理不同的时间格式
    if "." in time_str:
        # 格式如 "00:00:00.123"
        parts = time_str.split(".")
        time_part = parts[0]
        ms_part = parts[1][:3].ljust(3, "0")  # 左对齐，确保3位毫秒
    else:
        # 格式如 "00:00:00"
        time_part = time_str
        ms_part = "000"

    return f"{time_part},{ms_part}"


# 示例使用
# if __name__ == "__main__":
#     # 示例JSON数据
#     json_data = {
#         "contents1": {"cn": "大家好，今天我们来学习霍夫曼编码算法。", "time_stamp": ["00:00:00", "00:00:05"]},
#         "contents2": {"cn": "先从定长编码的问题说起。", "time_stamp": ["00:00:06", "00:00:10"]},
#     }

#     # 转换为SRT
#     srt_content = json_to_srt(json_data, "output.srt")
