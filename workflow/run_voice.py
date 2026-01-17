import os, json, asyncio
from tqdm.asyncio import tqdm

current_dir = os.path.dirname(os.path.abspath(__file__))


async def run_command(cmd, timeout=500):
    """异步执行单个命令，并设置超时时间"""
    try:
        process = await asyncio.create_subprocess_shell(cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, shell=True)
        try:
            # 设置超时
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout)
            if process.returncode != 0:
                print(f"命令执行出错: {stderr.decode('gbk', errors='replace')}")
                return False
            return True
        except asyncio.TimeoutError:
            print(f"命令执行超时: {cmd}")
            process.kill()  # 尝试终止进程
            await process.wait()  # 等待进程终止
            return False
    except Exception as e:
        print(f"执行命令时出错: {str(e)}")
        return False


async def run_voice_synthesis(specified_dir, json_file):
    """
    运行指定 python 代码，针对 json 内容合成音频

    ### Args:
    - specified_dir (str): 在指定文件夹下检索文件
    - json_file (str): json 解说词文件名。

    ### Returns:
    - stderr (str): 若执行成功，返回空字符串；若执行出错，返回错误信息。
    """

    json_file_path = ""
    # 在当前目录下查找 json 文件
    for root, dirs, files in os.walk(specified_dir):
        for file in files:
            if file == json_file:
                json_file_path = os.path.join(root, file)
                break

    if not json_file_path:
        print(f"未找到文件 {json_file}")
        return

    # 读取 json 文件
    try:
        with open(json_file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"读取文件时发生错误: {e}")

    commands = []
    number_of_contents = len(data)

    # 先执行环境切换
    initial_cmd = f'cd /d "{current_dir}" && E:/anaconda3/Scripts/activate.bat && conda activate genietts'
    env_switch = await run_command(initial_cmd)
    if not env_switch:
        print("genie_tts 环境切换失败")
        return
    else:
        print("genie_tts 环境切换成功")

    # 运行命令
    part_cmd = "E:/anaconda3/envs/genietts/python.exe e:/ma/python/workflow/voice_synthesis.py"

    for i in range(number_of_contents):
        content_key = f"contents{i + 1}"
        commentary_text = data[content_key]["cn"]
        args = f' --text "{commentary_text}" --index {i+1}'  # 添加参数
        full_cmd = f"{part_cmd} {args}"

        commands.append((full_cmd, i + 1))

    print(f"\n开始语音合成，共有 {number_of_contents} 个任务...")

    # 使用 tqdm 显示进度条
    # total=number_of_contents: 设置进度条的总长度为number_of_contents，这通常表示要处理的总项目数
    # desc="语音合成进度": 设置进度条的描述文本为"语音合成进度"
    # unit="个": 设置进度单位为"个"
    # bar_format: 自定义进度条的显示格式，包含以下部分：
    #   {l_bar}: 左边的进度条
    #   {bar}: 进度条主体
    #   {n_fmt}: 当前进度数
    #   {total_fmt}: 总数
    #   {elapsed}: 已用时间
    #   {remaining}: 预计剩余时间
    #   {rate_fmt}: 处理速率
    #   {postfix}: 额外的后缀信息
    pbar = tqdm(total=number_of_contents, desc="语音合成进度", unit="个", bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}{postfix}]")

    MAX_CONCURRENT = 3  # 设置最大并发数
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)
    success_count = 0
    failed_tasks = []

    async def process_command(cmd, index):
        """处理单个命令"""
        async with semaphore:
            try:
                success = await run_command(cmd)
                if success:
                    return True, index
                else:
                    return False, index
            except Exception as e:
                print(f"\n处理任务 {index} 时出错: {e}")
                return False, index

    # 创建所有任务
    tasks = [process_command(cmd, idx) for cmd, idx in commands]

    # 使用 asyncio.as_completed 按完成顺序处理任务
    for future in asyncio.as_completed(tasks):
        success, idx = await future
        pbar.update(1)

        if success:
            success_count += 1
            pbar.set_postfix_str(f"成功: {success_count}/{number_of_contents}")
        else:
            failed_tasks.append(idx)
            print(f"\n⚠️ 任务 {idx} 执行失败")

    pbar.close()

    # 打印最终结果
    print("\n" + "=" * 50)
    print(f"语音合成完成!")
    print(f"成功: {success_count}/{number_of_contents} 个")
    if failed_tasks:
        print(f"失败: {len(failed_tasks)} 个 (任务编号: {failed_tasks})")
    print("=" * 50)


# async def main():
#     try:
#         await run_voice_synthesis("./", "commentary.json")
#     except Exception as e:
#         print(f"程序执行出错: {e}")
#     finally:
#         # 确保事件循环退出前清理所有资源
#         tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
#         for task in tasks:
#             task.cancel()
#         await asyncio.gather(*tasks, return_exceptions=True)


# if __name__ == "__main__":
#     asyncio.run(main())
