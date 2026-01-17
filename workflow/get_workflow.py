import subprocess, os, requests, json, time, webbrowser, psutil

from typing import Optional, Dict, Any


# def docker_run_with_admin_and_check():
#     """
#     以管理员身份启动 Docker Desktop，
#     并每隔 2 秒持续检测是否已经运行
#     """

#     try:
#         command = 'Start-Process "D:\\Program Files\\Docker\\Docker Desktop.exe" -Verb RunAs'
#         subprocess.run(["powershell", "-Command", command])

#         # 检查 Docker Desktop 是否已经运行
#         docker_is_run = False
#         while not docker_is_run:
#             # 遍历所有进程，检查是否有 Docker Desktop 进程
#             for proc in psutil.process_iter(["name"]):
#                 if proc.info["name"] == "Docker Desktop.exe":
#                     docker_is_run = True
#                     break
#             time.sleep(2)
#         print("Docker 启动成功")
#         time.sleep(5)  # 额外等待 5 秒
#     except Exception as e:
#         print(f"Docker 启动出错: {e}")


# # 启动 ollama 服务
# os.system('start cmd /k "ollama serve"')

# docker_run_with_admin_and_check()

# # 额外等待 5 秒
# time.sleep(5)

# # 打开浏览器访问本地服务
webbrowser.open("http://127.0.0.1")
time.sleep(5)


def enhanced_debug_workflow(want_to_say: str):
    """
    增强版调试工作流执行过程

    ### Args:
    - want_to_say: 要执行的工作流输入参数

    ### Returns:
    - 返回工作流执行结果, 写入文件 output.txt
    """

    API_KEY = "app-N9PgzbIUJKjwIkNvEpAI1gE0"
    WORKFLOW_URL = "http://127.0.0.1/v1/workflows/run"

    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

    # 使用流式模式便于调试
    payload = {"inputs": {"algorithm_sentence": want_to_say}, "response_mode": "streaming", "user": "BewiZ"}

    print("开始执行工作流，使用流式模式进行调试...")
    print("=" * 60)

    # 存储节点信息用于分析
    nodes_info = {}
    current_node_index = 0

    try:
        response = requests.post(WORKFLOW_URL, headers=headers, json=payload, stream=True, timeout=30)

        if response.status_code != 200:
            print(f"请求失败，状态码: {response.status_code}")
            print(f"错误信息: {response.text}")
            return

        print("接收流式事件:\n")

        for line in response.iter_lines():
            if line:
                # 处理 SSE 格式
                if line.startswith(b"data: "):  # 只处理 data 行
                    data_str = line[6:].decode("utf-8", errors="ignore")
                    if data_str.strip():
                        try:
                            event_data = json.loads(data_str)
                            event_type = event_data.get("event")

                            print(f"\n{'='*60}")
                            print(f"事件: {event_type}")
                            print(f"{'='*60}")

                            # 根据不同事件类型处理
                            if event_type == "workflow_started":  # 处理工作流开始
                                print(f"工作流执行ID: {event_data.get('workflow_run_id')}")
                                print(f"任务ID: {event_data.get('task_id')}")
                                workflow_data = event_data.get("data", {})
                                print(f"工作流ID: {workflow_data.get('workflow_id')}")
                                print(f"开始时间: {workflow_data.get('created_at')}")

                            elif event_type == "node_started":  # 处理节点开始
                                node_data = event_data.get("data", {})
                                node_id = node_data.get("node_id")
                                node_type = node_data.get("node_type")
                                node_title = node_data.get("title")
                                current_node_index = node_data.get("index")

                                print(f"节点索引: {current_node_index}")
                                print(f"节点ID: {node_id}")
                                print(f"节点类型: {node_type}")
                                print(f"节点标题: {node_title}")
                                print(f"前置节点ID: {node_data.get('predecessor_node_id')}")
                                print(f"开始时间: {node_data.get('created_at')}")

                                # 存储节点信息
                                nodes_info[node_id] = {
                                    "index": current_node_index,
                                    "type": node_type,
                                    "title": node_title,
                                    "start_time": node_data.get("created_at"),
                                    "inputs": node_data.get("inputs", {}),
                                    "status": "started",
                                }

                                # 打印节点输入
                                if node_data.get("inputs"):  # 有输入时显示
                                    print(f"节点输入:")
                                    for key, value in node_data.get("inputs", {}).items():
                                        if isinstance(value, str) and len(value) > 200:
                                            print(f"  {key}: {value[:200]}...")
                                        else:
                                            print(f"  {key}: {value}")

                            elif event_type == "text_chunk":  # 处理文本块
                                text_data = event_data.get("data", {})
                                text_content = text_data.get("text", "")
                                from_variable = text_data.get("from_variable_selector", [])

                                print(f"文本块来源: {from_variable}")
                                print(f"文本内容: {text_content}")

                            elif event_type == "node_finished":  # 处理节点完成
                                node_data = event_data.get("data", {})
                                node_id = node_data.get("node_id")
                                node_type = node_data.get("node_type")
                                status = node_data.get("status")
                                elapsed_time = node_data.get("elapsed_time")

                                print(f"节点索引: {node_data.get('index')}")
                                print(f"节点ID: {node_id}")
                                print(f"节点类型: {node_type}")
                                print(f"状态: {status}")
                                print(f"耗时: {elapsed_time}s")

                                # 更新节点信息
                                if node_id in nodes_info:
                                    nodes_info[node_id]["status"] = status
                                    nodes_info[node_id]["elapsed_time"] = elapsed_time
                                    nodes_info[node_id]["finished_time"] = node_data.get("created_at")

                                # 显示 tokens 使用情况
                                metadata = node_data.get("execution_metadata", {})
                                if metadata:
                                    tokens = metadata.get("total_tokens")
                                    price = metadata.get("total_price")
                                    currency = metadata.get("currency")
                                    if tokens:
                                        print(f"Tokens 使用: {tokens}")
                                    if price and currency:
                                        print(f"费用: {price} {currency}")

                                # # 显示节点输出（无论成功还是失败）
                                # outputs = node_data.get("outputs")
                                # if outputs:
                                #     print(f"节点输出:")
                                #     try:
                                #         # 尝试美化和格式化输出
                                #         formatted_output = json.dumps(outputs, ensure_ascii=False, indent=2)
                                #         print(formatted_output)
                                #     except:
                                #         # 如果无法格式化为 JSON，直接打印
                                #         print(f"  {outputs}")

                                # # 显示节点过程数据（如果有）
                                # process_data = node_data.get("process_data")
                                # if process_data:
                                #     print(f"节点过程数据:")
                                #     try:
                                #         formatted_process = json.dumps(process_data, ensure_ascii=False, indent=2)
                                #         print(formatted_process[:500] + ("..." if len(formatted_process) > 500 else ""))
                                #     except:
                                #         print(f"  {str(process_data)[:500]}...")

                                # 如果节点失败，显示详细信息
                                if status == "failed":
                                    error_msg = node_data.get("error", "")
                                    print(f"错误信息: {error_msg}")

                                    # 特别关注 JSON 解析错误
                                    if "json" in error_msg.lower():
                                        print("⚠️ 检测到 JSON 解析错误！")
                                        print("可能原因:")
                                        print("  1. LLM 节点返回了非 JSON 格式的文本")
                                        print("  2. 代码节点返回了无效 JSON")
                                        print("  3. 外部 API 返回了非 JSON 响应")

                                        # 检查输出内容
                                        if outputs:
                                            print("输出内容分析:")
                                            print(f"  输出类型: {type(outputs)}")
                                            if isinstance(outputs, str):
                                                print(f"  输出长度: {len(outputs)} 字符")
                                                print(f"  输出预览: {outputs[:200]}...")
                                                # 检查是否是有效的 JSON
                                                try:
                                                    json.loads(outputs)
                                                    print("  ✓ 输出是有效的 JSON 字符串")
                                                except json.JSONDecodeError as e:
                                                    print(f"  ✗ 输出不是有效的 JSON: {e}")
                                                    # 尝试从文本中提取 JSON
                                                    import re

                                                    json_match = re.search(r"\{.*\}", outputs, re.DOTALL)
                                                    if json_match:
                                                        print(f"  发现可能的 JSON 片段，位置: {json_match.start()}-{json_match.end()}")
                                                        print(f"  JSON 片段预览: {json_match.group()[:200]}...")

                            elif event_type == "workflow_finished":  # 处理工作流完成
                                workflow_data = event_data.get("data", {})
                                status = workflow_data.get("status")
                                elapsed_time = workflow_data.get("elapsed_time")
                                total_tokens = workflow_data.get("total_tokens")

                                print(f"工作流状态: {status}")
                                print(f"总耗时: {elapsed_time}s")
                                print(f"总 Tokens: {total_tokens}")
                                print(f"总步数: {workflow_data.get('total_steps')}")
                                print(f"开始时间: {workflow_data.get('created_at')}")
                                print(f"结束时间: {workflow_data.get('finished_at')}")

                                # 如果工作流失败
                                if status == "failed":
                                    error_msg = workflow_data.get("error", "")
                                    print(f"失败原因: {error_msg}")

                                    # 分析节点执行情况
                                    print(f"\n节点执行情况分析:")
                                    print(f"{'='*60}")
                                    for node_id, info in sorted(nodes_info.items(), key=lambda x: x[1]["index"]):
                                        print(f"节点 {info['index']}: {info['title']} ({info['type']})")
                                        print(f"  状态: {info.get('status', 'unknown')}")
                                        if "elapsed_time" in info:
                                            print(f"  耗时: {info['elapsed_time']}s")
                                        print()

                                    outputs = workflow_data.get("outputs", {})
                                    if outputs:
                                        print(f"最终输出内容:")
                                        print(json.dumps(outputs, ensure_ascii=False, indent=2))

                                # 如果工作流成功
                                elif status == "succeeded":
                                    outputs = workflow_data.get("outputs", {})
                                    if outputs:
                                        print(f"工作流成功执行！输出结果:")
                                        # print(json.dumps(outputs, ensure_ascii=False, indent=2))

                            elif event_type == "ping":
                                # 忽略 ping 事件
                                pass

                            elif event_type == "tts_message":
                                print(f"TTS 音频消息，message_id: {event_data.get('message_id')}")

                            elif event_type == "tts_message_end":
                                print(f"TTS 音频消息结束，message_id: {event_data.get('message_id')}")

                            else:
                                print(f"未知事件类型: {event_type}")
                                print(f"完整事件数据: {json.dumps(event_data, ensure_ascii=False, indent=2)}")

                        except json.JSONDecodeError as e:
                            print(f"JSON解析错误: {e}")
                            print(f"原始数据: {data_str[:200]}...")
                            print(f"完整数据: {data_str}")
                        except Exception as e:
                            print(f"处理事件时出错: {e}")
                            import traceback

                            traceback.print_exc()
                            print(f"原始数据: {data_str[:100]}")

    except requests.exceptions.Timeout:
        print("请求超时")
    except Exception as e:
        print(f"执行工作流时出错: {str(e)}")
        import traceback

        traceback.print_exc()

    return json.dumps(outputs, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    input_text = "请以霍夫曼编码为主题，使用Manim生成视频"
    output_json = enhanced_debug_workflow(input_text)
    try:
        output_text = json.loads(output_json)["code"]
    except:
        print("json获取code错误")
        output_text = output_json
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(output_text)
