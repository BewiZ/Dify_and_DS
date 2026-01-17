import os, re, argparse

os.environ["GENIE_DATA_DIR"] = r"D:\tools\GenieData"
import genie_tts as genie

current_dir = os.path.dirname(os.path.abspath(__file__))
current_dir = re.sub(r"\\", "/", current_dir)
current_file_name = os.path.basename(__file__)
total_path = current_dir + "/" + current_file_name

name = "feibi"
base_path = rf"D:\tools\GenieModel\CharacterModels\v2ProPlus\{name}"

# 加载角色语音模型
genie.load_character(
    character_name=f"{name}",
    onnx_model_dir=base_path + r"\tts_models",
    language="zh",  # 替换为语言代码，例如 'en', 'zh', 'jp'
)

# 设置参考音频（用于情感和语调克隆）
genie.set_reference_audio(
    character_name=f"{name}",
    audio_path=base_path + r"\prompt_wav\zh_vo_Main_Linaxita_2_1_10_26.wav",
    audio_text="在此之前，请您务必继续享受旅居拉古那的时光。",
)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", type=str, required=True, help="要合成的文本")
    parser.add_argument("--index", type=int, required=True, help="音频文件索引")
    return parser.parse_args()


args = parse_args()


def voice_main(name, text, index):
    """
    运行 TTS 推理并生成音频

    ### Args:
    - `name` (str): 角色名称
    - `text` (str): 要合成的文本
    - `index` (int): 音频文件索引
    """
    genie.tts(
        character_name=f"{name}",
        text=text,  # 要合成的文本
        play=False,  # 直接播放音频
        save_path=rf".\voice\output{index}.mp3",  # 输出音频文件路径
    )


voice_main(name, args.text, args.index)
