import subprocess, json, os
from check_json import get_vedio_duration, time_to_seconds


def add_voices(json_file, voice_file, video_file_input, video_file_output):
    """
    使用ffmpeg添加音频

    ### Args:
    - json_file: json文件路径
    - voice_file: 音频文件夹路径
    - video_file_input: 需要添加音频的视频文件的路径
    - video_file_output: 添加音频后的视频文件的路径
    """

    try:
        with open(json_file, "r", encoding="utf-8") as f:
            json_data = json.load(f)
    except Exception as e:
        print(f"读取文件时发生错误: {e}")
        return

    # 初始化音频滤镜列表和输入列表
    audio_filters = []
    inputs = ["-i", video_file_input]

    total_duration = time_to_seconds(json_data[f"contents{len(json_data)}"]["time_stamp"][1])

    # 创建静音音频作为基础
    audio_filters.append(f"aevalsrc=0:d={total_duration}:s=32000[silence]")

    # 收集所有音频片段滤镜
    audio_segments = []

    for i in range(len(json_data)):
        time_list = json_data[f"contents{i + 1}"]["time_stamp"]
        start_time = time_to_seconds(time_list[0])
        duration = time_to_seconds(time_list[1]) - start_time

        # 添加音频文件作为输入
        audio_path = os.path.join(voice_file, f"output{i + 1}.mp3")
        inputs.extend(["-i", audio_path])

        # 获取单段音频实际时长
        cmd_duration = f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{audio_path}"'
        try:
            result = subprocess.run(cmd_duration, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            audio_duration = float(result.stdout.strip())
        except Exception as e:
            print(f"获取音频时长失败: {e}")
            audio_duration = duration

        # 构建音频处理滤镜链
        audio_index = i + 1  # 因为视频是输入0
        filter_chain = f"[{audio_index}:a]"

        # 如果音频时长超过规定时长，添加加速滤镜
        if audio_duration > duration:
            speed_factor = audio_duration / duration
            filter_chain += f"atempo={speed_factor},"

        # 使用adelay在正确的时间点插入音频
        delay_ms = int(start_time * 1000)  # 转换为毫秒
        filter_chain += f"adelay={delay_ms}|{delay_ms}[a{i}]"
        audio_filters.append(filter_chain)

        audio_segments.append(f"[a{i}]")

    # 将所有音频段与静音混合
    mix_inputs = "".join(audio_segments)
    audio_filters.append(f"[silence]{mix_inputs}amix=inputs={len(audio_segments)+1}:duration=longest,volume=2.0[mixed]")

    cmd = [
        "ffmpeg",
        *inputs,
        "-filter_complex",
        ";".join(audio_filters),
        "-map",
        "0:v",  # 使用第一个输入的视频流
        "-map",
        "[mixed]",  # 使用混合后的音频
        "-map",
        "0:s?",  # 保留所有字幕流
        "-c:v",
        "copy",  # 视频编码直接复制
        "-c:a",
        "aac",  # 音频使用aac编码
        "-b:a",
        "192k",  # 设置音频比特率
        "-c:s",
        "copy",  # 字幕编码直接复制
        "-y",  # 覆盖输出文件
        video_file_output,
    ]

    print("执行命令:", " ".join(cmd))

    try:
        result = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
        stdout, stderr = result.communicate()

        if result.returncode != 0:
            print(f"添加人声时发生错误: {stderr}")
        else:
            print("添加人声成功！")
    except Exception as e:
        print(f"执行ffmpeg命令时发生错误: {e}")


if __name__ == "__main__":

    add_voices("./revised_vedio/commentary.json", "./voice", "./revised_vedio/output_with_subtitle.mp4", "./revised_vedio/output_with_subtitle_and_voice.mp4")
