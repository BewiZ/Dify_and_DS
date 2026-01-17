import subprocess
import json, os


def format_duration(duration, hours=False):
    """
    format_duration 的 Docstring

    ### Args:
    - duration (float): 视频时长

    ### Returns:
    - formatted_duration (str): 格式化后的视频时长
    """
    hours = int(duration // 3600)
    minutes = int((duration % 3600) // 60)
    seconds = float(duration % 60)
    if hours:
        formatted_duration = f"{hours:02d}:{minutes:02d}:{seconds:05.2f}"
    else:
        formatted_duration = f"{minutes:02d}:{seconds:05.2f}"
    return formatted_duration


def get_vedio_duration(json_file_path, video_path):
    """
    check_json 的 Docstring

    ### Args:
    - json_file_path (str): json 文件路径
    - video_path (str): 视频文件路径

    ### Returns:
    - duration (float): 视频时长
    - last_time_index (float): json 中最后的时间间隔
    """
    try:
        data = None

        if not os.path.exists(json_file_path):
            print(f"错误：JSON文件不存在: {json_file_path}")
            return None, None

        with open(json_file_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                print(f"错误：JSON文件格式错误: {json_file_path}")
                return None, None

        last_time_index = data[f"contents{len(data)}"]["time_stamp"]
        print(f"json 中最后的时间间隔：{last_time_index}")

        full_cmd = f"ffprobe -v error -select_streams v:0 -show_entries stream=duration -of json {video_path}"
        try:
            result = subprocess.Popen(full_cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="gbk", errors="replace")

            stdout, stderr = result.communicate()
            if result.returncode != 0:
                print(f"获取视频时间错误: {stderr}")
            # else:
            #     print(f"获取视频时间成功: {stdout}")

            info = json.loads(stdout)

            if "streams" in info and len(info["streams"]) > 0:
                duration = float(info["streams"][0]["duration"])
                return format_duration(duration), last_time_index
            else:
                raise ValueError("未找到视频流信息")
        except Exception as e:
            print(f"终端运行失败: {e}")
    except Exception as e:
        print(f"读取 json 失败: {e}")


def time_to_seconds(time_str: str):
    """
    将时间字符串转换为秒数
    - 格式:
        - HH:MM:SS
        - MM:SS.SSS
        - MM:SS,SSS

    ### Args:
    - time_str (str): 时间字符串

    ### Returns:
    - total_seconds (float): 秒数
    """

    total_seconds = 0
    # 格式: HH:MM:SS
    if time_str.count(":") == 2:
        parts = time_str.split(":")
        total_seconds = int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])

    elif time_str.count(":") == 1 and time_str.count(".") == 1:
        parts = time_str.split(":")
        minute = parts[0]
        seconds = parts[1]
        total_seconds = int(minute) * 60 + float(seconds)
    elif time_str.count(":") == 1 and time_str.count(",") == 1:
        part_1 = time_str.split(":")
        minute = part_1[0]
        part_2 = part_1[1].split(",")
        seconds = part_2[0]
        microseconds = part_2[1]

        total_seconds = int(minute) * 60 + int(seconds) + int(microseconds) / 100

    return total_seconds


if __name__ == "__main__":
    duration = get_vedio_duration(r".\revised_vedio\commentary.json", r".\media\videos\Manim_to_be_run\480p15\HuffmanCoding.mp4")
    print(duration)
