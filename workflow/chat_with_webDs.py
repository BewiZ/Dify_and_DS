from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.edge.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options as EdgeOptions
import time, re, os, pyperclip, json
from run_py import run_manim_script
from file_check import check_all_mp4
from check_json import get_vedio_duration, time_to_seconds


class TalkToDeepSeek:

    def __init__(self, driver_path: str):
        self.service = Service(executable_path=driver_path)
        self.driver = None
        self.account = None
        self.password = None

    @staticmethod
    def get_between_contents(text: str):
        matches = list(re.finditer(r"-+\n", text))
        if len(matches) != 2:
            start = matches[0].end()
            print("匹配出错，仅找到一条分割线。")
            return text[start:].strip()
        # 获取到第二个匹配之间的内容
        end = matches[1].start()
        return text[start:end].strip()

    @staticmethod
    def get_code(text: str):
        """获取代码块内容"""
        match = ""
        pattern = r"```(?:\w+)?\s*([\s\S]*?)```"
        match = re.search(pattern, text)
        code = match.group(1) if match else text
        return code

    def wait_for_body(self, timeout=20):
        """
        等待body元素出现

        ### Returns:
        - `bool`: 是否成功等待到body元素
        """
        try:
            WebDriverWait(self.driver, timeout).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            return True
        except TimeoutException:
            return False

    def wait_for_reply(self, index):
        """
        等待回复生成完成

        ### Args:
        - `index (int)`: 等待时间(s)
        """
        start_time = time.time()
        max_retries = 3  # 最大重试次数
        retry_count = 0
        while True:
            try:
                # 检查是否为箭头按钮
                arrow_button = self.driver.find_elements(By.CSS_SELECTOR, "div[role='button'].bcc55ca1:has(path[d^='M8.3125 0.981587C8.66767 1.0545'])")
                if not arrow_button:
                    print("还在回复中...")
                else:
                    break
            except Exception as e:
                error_msg = str(e)
                print(f"检查加载状态时出错: {error_msg}")
                print("尝试刷新页面...")

                # 检查是否是页面崩溃错误
                if "STATUS_ACCESS_VIOLATION" in error_msg or "chrome not reachable" in error_msg.lower():
                    print("检测到页面崩溃，尝试重启浏览器...")

                    if retry_count >= max_retries:
                        print("已达到最大重试次数，放弃恢复")
                        raise Exception("页面崩溃无法恢复")

                    retry_count += 1
                    print(f"第{retry_count}次尝试恢复...")
                else:
                    print("尝试刷新页面...")

                    # 方法1：使用driver.refresh()
                    try:
                        self.driver.refresh()
                        print("使用refresh()刷新页面成功")
                    except Exception as e:
                        print(f"refresh()刷新失败: {e}")

                        # 方法2：使用JavaScript刷新
                        try:
                            self.driver.execute_script("location.reload()")
                            print("使用JavaScript刷新页面成功")
                            time.sleep(3)
                        except Exception as js_error:
                            print(f"JavaScript刷新失败: {js_error}")

                            # 方法3：使用F5按键
                            try:
                                actions = ActionChains(self.driver)
                                actions.key_down(Keys.F5).key_up(Keys.F5).perform()
                                print("使用F5按键刷新页面成功")
                            except Exception as e:
                                print(f"F5按键刷新失败: {e}")

                                # 方法4：重新加载当前URL
                                try:
                                    self.driver.get(self.driver.current_url)
                                    print("使用URL重新加载页面成功")
                                except Exception as e:
                                    print(f"URL重新加载失败: {e}")
                                    raise Exception("所有刷新方法都失败")

                    # 等待页面加载
                    is_body_exist = self.wait_for_body()
                    if is_body_exist:
                        time.sleep(index * 2)  # 等待页面加载
                    else:
                        raise Exception("页面加载超时")

            time.sleep(index)
        print(f"回复已生成完成，耗时{round(time.time() - start_time, 1)}s")

    def initialize_driver(self):
        """初始化浏览器驱动"""
        # 创建 Edge 选项
        edge_options = EdgeOptions()

        edge_options.add_argument("--disable-blink-features=AutomationControlled")  # 禁用自动化控制检测
        edge_options.add_argument("--disable-extensions")  # 禁用扩展

        edge_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])  # 禁用日志和自动化控制检测
        edge_options.add_experimental_option("useAutomationExtension", False)  # 禁用自动化扩展

        self.driver = webdriver.Edge(service=self.service)

    def load_credentials(self, file_path="deepseek_account.txt"):
        """加载登录凭据"""
        with open(file_path, "r", encoding="utf-8") as file:
            total = file.read().splitlines()
            self.account = total[0].strip()
            self.password = total[1].strip()

    def login(self):
        """执行登录操作"""
        self.driver.get("https://chat.deepseek.com/")
        if not self.wait_for_body():
            raise Exception("页面加载超时")

        try:
            login_method_button = WebDriverWait(self.driver, 3).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.ds-sign-in-form__social-button")))
            login_method_button.click()
            print("已切换登录方式")
        except TimeoutException:
            print("未找到登录方式切换按钮，继续使用当前登录方式")

        input_field = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"].ds-input__input')))
        input_field.send_keys(self.account)

        password_field = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="password"].ds-input__input')))
        password_field.send_keys(self.password)

        signin_button = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.ds-atom-button.ds-basic-button.ds-basic-button--primary")))
        signin_button.click()

        if not self.wait_for_body():
            raise Exception("页面加载超时")

    def enable_features(self):
        """启用深度思考和联网搜索功能"""
        deepthink_button = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, '//div[@role="button"]//span[normalize-space()="深度思考"]')))
        search_button = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, '//div[@role="button"]//span[normalize-space()="联网搜索"]')))
        deepthink_button.click()
        search_button.click()

    def send_message(self, message):
        """
        发送消息

        ### Arg:
        - `message`: 要发送的消息

        ### Return:
        - None
        """
        textarea = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'textarea[placeholder="给 DeepSeek 发送消息 "]')))
        pyperclip.copy(message)  # 复制代码到剪贴板
        textarea.send_keys(Keys.CONTROL + "v")  # 使用 Ctrl+V 粘贴代码

        try:
            button = WebDriverWait(self.driver, 20).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "div[role='button']._7436101")))
            page_source_before = self.driver.page_source
            button.click()
            if self.driver.page_source != page_source_before:
                textarea.send_keys(Keys.ENTER)
                print("已使用回车键发送消息。")
            else:
                print("已使用按钮发送消息。")
        except Exception as e:
            print("点击发送按钮失败:", e)

    def click_copy_button(self):
        """
        在页面中查找最后一个复制按钮并点击获取最后回复的内容

        ### Returns:
        - `pasted_content (str)`: 最后一个回复的内容
        """
        copy_buttons = self.driver.find_elements(By.CSS_SELECTOR, "div[role='button'].db183363:has(path[d^='M6.14923 4.02032C7.11191 4.02032 7.87977'])")

        if not copy_buttons:
            print("未找到复制按钮。")
            return

        last_copy_button = copy_buttons[-1]
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", last_copy_button)
        time.sleep(1)

        try:
            last_copy_button.click()
            print("已点击最终复制按钮。")
        except Exception as e:
            print("点击最终复制按钮失败，尝试使用JavaScript点击:", e)
            self.driver.execute_script("arguments[0].click();", last_copy_button)
        # 获取剪贴板内容
        pasted_content = pyperclip.paste()

        return pasted_content

    def get_response_and_file(self, index, file_name, write_to_file_path="./", is_code=True, get_title=True):
        """
        获取回复并写入代码

        ### Args:
        - `index (int)`: 等待时间
        - `file_name (str)`: 文件名（包含后缀）
        - `write_to_file_path (str)`: 写入文件的路径（默认，当前路径）
        - `is_code (bool)`: 是否需要代码文件（默认，是）
        - `get_title (bool)`: 是否需要获取标题（默认，是）

        ### Returns:
        - `code_blocks/whole_content (str)`: 获取的代码块或全部回复内容
        - `file_path (str)`: 写入的文件路径
        - `tiltle (str)`: Manim 标题
        """
        self.wait_for_reply(index)
        title = whole_content = code_blocks = ""
        try:
            # 获取剪贴板内容
            whole_content = self.click_copy_button()

            if whole_content:
                try:
                    total_file_path = os.path.join(write_to_file_path, file_name)

                    os.makedirs(write_to_file_path, exist_ok=True)

                    with open(f"{total_file_path}", "w", encoding="utf-8") as file:
                        # 判断是否需要写入代码
                        if is_code:
                            code_blocks = self.get_code(whole_content)
                            if not code_blocks:
                                print("警告：未找到代码块")
                                return None, None, None
                            if get_title:
                                title_matched = re.search(r"class\s*(.*?)\(Scene\)", code_blocks)
                                title = title_matched.group(1) if title_matched else None
                            file.write(code_blocks)
                        else:
                            file.write(whole_content)
                        print(f"已将回复内容写入{file_name}文件。")
                        file_path = os.path.dirname(os.path.abspath(f"{total_file_path}"))
                        return code_blocks if is_code else whole_content, file_path, title if title else None

                except Exception as e:
                    print(f"写入为{file_name}文件失败:", e)
            else:
                print("剪贴板内容为空。")
                return None, None, None
        except Exception as e:
            print("获取回复失败:", e)
            return None, None, None

    def check_and_retry(self, origin_code, file_name, selected_file_path, title="", vedio_quality="l", recover=True, vedio_path="./"):
        """
        检查或运行代码，并重新尝试

        ### Args:
        - `origin_code (str/json)`: 原始代码
        - `file_name (str)`: 文件名
        - `selected_file_path (str)`: 选中的文件路径
        - `title (str)`: 脚本标题（默认 空）
        - `vedio_quality (str)`: 视频质量（默认 low）（对于 Manim）
        - `recover (bool)`: 是否覆盖原始代码文件
        - `vedio_path (str)`: 视频路径（默认：当前脚本路径）

        ### Returns:
        - 若为 `py` 文件，返回：
            - `update_code (str)`: 更新后的代码
            - `file_dict (dict)`: 文件字典
        - 若为 `json` 文件，返回：
            - `json_data`: 更新后的 JSON
            - `json_path`: 更新后的 JSON 文件路径
        """
        # 获取后缀
        suffix = file_name.split(".")[1]

        if suffix == "py":
            times = 0  # 次数
            file_dict = {}  # 初始化文件字典
            is_file_exist = False
            update_code = origin_code  # 初始化为原始代码

            # 第一次运行是否出现错误
            error_message, raw_err = run_manim_script(file_name, selected_file_path, title, vedio_quality)
            is_file_exist, file_dict = check_all_mp4(vedio_path, file_name.split(".")[0], title, vedio_quality)

            # 如果出现错误，且文件不存在，则尝试重新运行
            while error_message and not is_file_exist:

                # print("上次代码出现错误:", error_message)
                print("上次代码出现错误:")
                print("尝试再次获取代码...")
                time.sleep(1)
                times += 1  # 错误次数 + 1

                try:
                    self.send_message(update_code + "\n" * 3 + error_message)
                    if recover:  # 覆盖原始代码文件
                        update_code, update_manim_path, new_title = self.get_response_and_file(index=2, file_name=file_name)
                        error_message, raw_err = run_manim_script(file_name, update_manim_path, new_title)
                    else:
                        new_name = f"updated_code_{times}.py"
                        update_code, update_manim_path, new_title = self.get_response_and_file(index=2, file_name=new_name)
                        error_message, raw_err = run_manim_script(new_name, update_manim_path, new_title)

                    # 代码运行完毕后，更新内容
                    print("vedio_path:", vedio_path)
                    print("file_name:", file_name)
                    print("title:", title)
                    print("vedio_quality:", vedio_quality)
                    is_file_exist, file_dict = check_all_mp4(vedio_path, file_name.split(".")[0], title, vedio_quality)
                    print("文件是否存在:", is_file_exist)
                    print("文件字典:", file_dict)
                except Exception as e:
                    print(f"再次发送消息出错: {str(e)}")

            return update_code, file_dict
        elif suffix == "json":

            # # 确保目录存在且有写入权限
            # try:
            #     os.makedirs(selected_file_path, exist_ok=True)
            #     print(f"目标目录: {selected_file_path}")
            # except Exception as e:
            #     print(f"创建目录失败: {e}")
            #     # 使用临时目录
            #     import tempfile

            #     selected_file_path = tempfile.mkdtemp(prefix="json_temp_")
            #     print(f"使用临时目录: {selected_file_path}")

            wrong_time = True
            json_data = None
            # 如果已经是字典，保持原样
            try:
                json_data = json.loads(origin_code)
            except json.JSONDecodeError:
                json_data = origin_code
            except Exception:
                json_data = origin_code

            json_path = os.path.join(selected_file_path, file_name)  # 获取 json 文件路径
            print(f"JSON文件路径: {json_path}")

            retry_count = 1

            while wrong_time:

                # 获取视频时长和 json 文件中的最后一段时间列表
                mp4_duration, last_time_index = get_vedio_duration(json_path, vedio_path)
                minute, second = mp4_duration.split(":")

                video_duration_sec = time_to_seconds(mp4_duration)
                json_end_time_sec = time_to_seconds(last_time_index[1])

                # json 文件中的时间大于生成的视频时长
                if json_end_time_sec > video_duration_sec:
                    print(f"时间不匹配: 视频时长{mp4_duration}, JSON结束时间{last_time_index[1]}")
                    print("json 文件中的时间大于生成的视频时长，重新生成...")

                    time.sleep(1)
                    print("尝试再次获取代码...")
                    print(f"当前第{retry_count}次重试生成解说词...")
                    try:
                        if isinstance(json_data, dict):
                            json_message_content = json.dumps(json_data, ensure_ascii=False, indent=4)
                        else:
                            json_message_content = str(json_data)

                        self.send_message(
                            json_message_content
                            + "\n" * 3
                            + f"代码生成得到的视频时长总共就{minute}分{second}秒，而 json 文件中的最后一段时间为{last_time_index[1]}，不匹配，请重新生成全部解说词，而不是以压缩时间等方法。仅生成一段 JSON。"
                        )

                        try:
                            new_json_data, new_json_path, _ = self.get_response_and_file(
                                index=5, file_name=file_name, write_to_file_path=selected_file_path, is_code=True, get_title=False
                            )
                        except Exception as e:
                            print(f"JSON 接收消息出错: {str(e)}")

                        if new_json_data is not None and new_json_path is not None:
                            json_data = new_json_data
                            json_path = os.path.join(new_json_path, file_name)
                            retry_count += 1

                            continue
                        else:
                            print("获取新JSON失败")
                            break
                    except Exception as e:
                        print(f"重新生成解说词时出错: {e}")
                        break
                else:
                    wrong_time = False
                    print(f"时间匹配: 视频时长{mp4_duration}, JSON结束时间{last_time_index[1]}")
                    print("json 文件中的时间小于或等于生成的视频时长，继续执行...")
                    break

            # if retry_count >= max_retries:
            #     print(f"已达到最大重试次数({max_retries})，使用当前的JSON数据")

            return json_data, json_path

    def quit(self):
        self.driver.quit()
