from srt_converter import json_to_srt
import subprocess, json


def add_subtitles(json_file, srt_file, video_file_input, video_file_output):
    """
    使用ffmpeg添加字幕作为软字幕轨道

    ### Args:
    - json_file: json文件路径
    - srt_file: srt文件路径
    - video_file_input: 需要添加字幕的视频文件的路径
    - video_file_output: 添加字幕后的视频文件的路径
    """
    try:
        with open(json_file, "r", encoding="utf-8") as f:
            json_data = json.load(f)
    except Exception as e:
        print(f"读取文件时发生错误: {e}")

    srt_content = json_to_srt(json_data, srt_file)
    full_cmd = f"ffmpeg -i {video_file_input} -i {srt_file} -c:v copy -c:a copy -c:s mov_text -metadata:s:s:0 language=chi {video_file_output}"
    result = subprocess.Popen(full_cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="gbk", errors="replace")

    stdout, stderr = result.communicate()
    if result.returncode != 0:
        print(f"添加字幕时发生错误: {stderr}")
    else:
        print(f"添加字幕成功: {stdout}")


# if __name__ == "__main__":
#     add_subtitles("./commentary.json", "./output.srt", "./media/videos/Manim_to_be_run/480p15/HuffmanCoding.mp4", "./output_with_subtitle.mp4")
