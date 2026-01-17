import os, subprocess, re
from pathlib import Path
from datetime import datetime


def delete_useless_message(error_message):
    """
    删除错误信息中的无用部分

    ### Args:
    - `error_message (str)`: 错误信息

    ### Returns:
    - `cleaned_message (str)`: 处理后的错误信息
    """

    # 使用正则表达式匹配以"Animation 数字:"开头的行，并将其替换为空字符串
    # ^ 表示行首
    # \d+ 匹配一个或多个数字
    # re.MULTILINE 使 ^ 匹配每行的开头
    pattern = r"^Animation \d+:.*$"
    # 使用re.sub替换匹配的行，保留其他内容
    cleaned_message = re.sub(pattern, "", error_message, flags=re.MULTILINE)
    # 删除可能产生的空行
    cleaned_message = re.sub(r"\n\s*\n", "\n", cleaned_message).strip()

    return cleaned_message if error_message else None


def run_manim_script(file_name, code_path, title, vedio_quality="l"):
    """
    在运行生成的 Manim 脚本文件。若显示错误信息，请根据提示进行修正。

    ### Args:
    - `file_name (str)`: Manim 脚本文件名（含后缀）。
    - `code_path (str)`: Manim 脚本文件所在目录。
    - `title (str)`: Manim 脚本中要执行的场景类名。
    - `vedio_quality (str)`: 视频质量（默认 low）

    ### Returns:
    - `cleaned_message (str)`: 若执行成功，返回空字符串；若执行出错，返回错误信息。

    manim -pql first_animation.py HelloManim
        manim: 调用 Manim 引擎
        -p: 运行后自动预览视频
        ql: q 控制质量(quality), l 为低质量（快速生成，适合调试）
        first_animation.py: 代码文件名
        HelloManim: 要执行的场景类名。
    """

    full_cmd = f'cd /d "{code_path}" && E:/anaconda3/Scripts/activate.bat && conda activate manim_env && manim -pq{vedio_quality} {os.path.join(code_path, f"{file_name}")} {title}'

    try:
        print("开始运行代码")
        # 执行命令并捕获输出
        result = subprocess.Popen(full_cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="gbk", errors="replace")

        stdout, stderr = result.communicate()

        cleaned_message = delete_useless_message(stderr)

        if stderr:
            if "ModuleNotFoundError" in stderr:
                print("请检查所需的Python包是否已安装")
            elif "SyntaxError" in stderr:
                print("代码语法错误，请检查生成的代码")

        return cleaned_message, stderr

    except Exception as e:
        return f"执行命令时出错: {str(e)}"


if __name__ == "__main__":
    cleaned_message, stderr = run_manim_script("Manim_to_be_run.py", "./", "HuffmanCoding")
    if cleaned_message:
        print("cleaned_message: ", cleaned_message)
    else:
        print("cleaned_message weei空ing")
