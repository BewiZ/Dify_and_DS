import os
from pathlib import Path
from datetime import datetime


def check_all_mp4(base_path, file_name, title, vedio_quality):
    """
    检查指定目录及其所有子目录下的 mp4 文件

    ### Args:
    - base_path (str): 指定的的目录路径
    - file_name (str): 路径，执行的python文件名
    - title (str): Manim 脚本中要执行的场景类名
    - vedio_quality (str): 视频质量
        - "l": "480p15"
        - "m": "720p30"
        - "hd": "1080p60"

    ### Returns:
    - is_file_exist (bool): 是否存在指定文件
    - file_dict: 包含所有文件信息的字典
    """

    # 初始化一个空字典，用于存储文件信息
    file_dict = {}
    # 将输入的路径字符串转换为Path对象，便于路径操作
    base_path = Path(base_path)
    # 定义视频质量的字典
    quality_dic = {"l": "480p15", "m": "720p30", "hd": "1080p60"}
    # 根据输入的视频质量获取对应的视频质量字符串
    curr_q = quality_dic[vedio_quality]

    is_file_exist = False

    # os.walk会递归遍历目录树，返回三元组(root, dirs, files)
    # root: 当前遍历的目录路径
    # dirs: 当前目录下的子目录列表
    # files: 当前目录下的文件列表
    if Path(base_path) / "media":
        base_path = Path(base_path) / f"media/videos/{file_name}/{curr_q}"
        for root, dirs, files in os.walk(base_path):
            # 跳过partial_movie_files目录
            if "partial_movie_files" in dirs:
                dirs.remove("partial_movie_files")

            # 遍历当前目录下的所有文件
            for file in files:
                # 构建文件的完整路径
                file_path = Path(root) / file
                # 计算相对于基础路径的相对路径
                # 这样可以使路径更简洁，便于后续处理
                relative_path = file_path.relative_to(base_path)
                # 将文件信息存入字典，使用相对路径作为键
                file_dict[str(relative_path)] = {
                    "full_path": str(file_path),  # 文件的完整路径
                    "size": str(round(file_path.stat().st_size / 1024**2, 2)) + "MB",  # 文件大小（字节）
                    "modified": datetime.fromtimestamp(file_path.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"),  # 文件最后修改日期
                }
                if f"{title}.mp4" == file:
                    is_file_exist = True

    return is_file_exist, file_dict


# # 示例用法
# base_path = "./"
# is_file_exist, file_info = check_all_mp4(base_path, "Manim_to_be_run", "HuffmanCoding", "l")
# print(file_info)
