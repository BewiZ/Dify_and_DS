from chat_with_webDs import TalkToDeepSeek
from run_voice import run_voice_synthesis
from subtitle_adding import add_subtitles
from voice_adding import add_voices
import time, asyncio, os


async def main():
    try:
        os.makedirs("./revised_vedio", exist_ok=True)
        # 检查目录权限
        if not os.access("./revised_vedio", os.W_OK) and os.access("./revised_vedio", os.R_OK):
            print("警告：没有写入权限，尝试修改目录权限")
            os.chmod("./revised_vedio", 0o777)
    except PermissionError as e:
        print(f"权限修改失败: {e}")
        return

    driver_path = "D:\\tools\\edgedriver_win64\\msedgedriver.exe"
    ttd = TalkToDeepSeek(driver_path)
    try:
        # 初始化浏览器。
        ttd.initialize_driver()
        # 获取登录信息
        ttd.load_credentials()
        # 登录
        ttd.login()
        # 启用深度思考和联网搜索功能
        ttd.enable_features()

        # 读取提示词
        with open("output.txt", "r", encoding="utf-8") as file:
            text = file.read()

        # 获取关键信息（分割线内的内容）
        try:
            message = ttd.get_between_contents(text)
        except Exception as e:
            message = text

        # 发送消息
        ttd.send_message(message)

        python_file_name = "Manim_to_be_run.py"

        # 获取代码，代码文件的路径， Manim 标题
        origin_code, manim_path, title = ttd.get_response_and_file(index=5, file_name=python_file_name)
        if not origin_code or not manim_path:
            print("获取代码失败")
            return

        # 运行代码，获取更新后的代码和视频信息
        try:
            updated_code, file_dict = ttd.check_and_retry(origin_code, python_file_name, manim_path, title=title)
            if not updated_code:
                print("代码更新失败")
                return
        except Exception as e:
            print(f"代码运行出错: {e}")
            return

        # 额外间隔
        time.sleep(1)

        # 若字典不为空，则输出文件信息
        if len(file_dict) != 0:
            print("-" * 30)
            vedio_name = list(file_dict.keys())[0]
            print("文件：", vedio_name)
            print("- 完整路径：", file_dict[vedio_name]["full_path"])
            print("- 文件大小：", file_dict[vedio_name]["size"])
            print("- 修改日期：", file_dict[vedio_name]["modified"])
            print("-" * 30 + "\n" + "代码生成完毕，即将开始生成解说词")
        else:
            return "文件字典为空，出错"

        mode_pattern = '{\n\t"contents1": {\n\t\t"cn": "这是一段d解说词。",\n\t\t"time_stamp": ["00:00:00", "00:00:10"]\n\t},\n\tcontents2: {\n\t\t"cn": "这是第二段段解说词。",\n\t\t"time_stamp": ["00:00:11", "00:00:20"]\n\t}\n}'
        ttd.send_message(
            updated_code
            + "\n" * 3
            + f"根据代码生成相互匹配的解说词\n模板严格依照：\n{mode_pattern}\n的 json 格式。同时确保每段解说词连贯，但不超过15到20字。使用更为人性化的语句，比如：“现在我们让A赋值为2”之类的。\n务必按照模板格式\n{mode_pattern}\n生成解说词，否则无法生成解说词。"
        )

        json_file_name = "commentary.json"

        # 获取生成的解说词
        commentary_contents, commentary_path, _ = ttd.get_response_and_file(index=5, file_name=json_file_name, write_to_file_path="./revised_vedio", is_code=True, get_title=False)

        # 检查生成的 json 文件是否合法
        updatedd_json = ttd.check_and_retry(commentary_contents, json_file_name, commentary_path, vedio_path=file_dict[vedio_name]["full_path"])

        # 退出浏览器
        try:
            ttd.quit()
        except Exception as e:
            print(f"浏览器关闭出错: {e}")

        # 添加字幕
        try:
            add_subtitles(
                os.path.join(commentary_path, json_file_name),
                os.path.join(commentary_path, "output.srt"),
                file_dict[vedio_name]["full_path"],
                os.path.join(commentary_path, "output_with_subtitle.mp4"),
            )
        except Exception as e:
            print(f"字幕添加出错: {e}")

        # 生成音频
        try:
            await run_voice_synthesis(commentary_path, json_file_name)
        except Exception as e:
            print(f"程序执行出错: {e}")
        finally:
            # 确保事件循环退出前清理所有资源
            tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)

        # 添加人声
        try:
            add_voices(
                os.path.join(commentary_path, json_file_name),
                "./voice",
                os.path.join(commentary_path, "output_with_subtitle.mp4"),
                os.path.join(commentary_path, "output_with_subtitle_and_voice.mp4"),
            )
        except Exception as e:
            print(f"人声添加出错: {e}")

    except Exception as e:
        print(f"运行出错: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())
