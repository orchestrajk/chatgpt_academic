"""
    函数插件（crazy_functions）的公共工具库。

    各个函数插件中重复出现的样板代码集中放在这里：
    1. 依赖检查、输入路径检查、文件清单搜集
    2. “向gpt提问 + 更新界面 + 记录history”的标准流程
    3. 把history写入报告文件并在界面上提示
    4. 长文本按token限制切分等文本处理工具
"""

import glob
import importlib
import os
import time

from toolbox import predict_no_ui_but_counting_down, report_execption, write_results_to_file

NORMAL = '正常'
WAITING_GPT = "[Local Message] waiting gpt response."


def announce_plugin_info(chatbot, history, info):
    """
        在界面上显示插件的基本信息：功能、贡献者。
    """
    chatbot.append(["函数插件功能？", info])
    yield chatbot, history, NORMAL


def check_dependencies(chatbot, history, txt, modules, install_advice):
    """
        尝试导入依赖，如果缺少依赖，则在界面上给出安装建议。
        modules: 需要导入的模块名列表
        install_advice: 建议的pip安装参数，例如'pdfminer beautifulsoup4'
        返回True表示依赖齐全，返回False表示调用方应当立即结束。
    """
    try:
        for module in modules:
            importlib.import_module(module)
    except Exception:
        report_execption(chatbot, history,
            a=f"解析项目: {txt}",
            b=f"导入软件依赖失败。使用该模块需要额外依赖，安装方法```pip install --upgrade {install_advice}```。")
        yield chatbot, history, NORMAL
        return False
    return True


def glob_file_manifest(project_folder, extensions):
    """
        在项目目录下递归搜索给定后缀的文件，返回文件清单。
        extensions: 后缀列表，例如['py', 'cpp']
    """
    file_manifest = []
    for extension in extensions:
        file_manifest.extend(glob.glob(f'{project_folder}/**/*.{extension}', recursive=True))
    return file_manifest


def prepare_file_manifest(txt, chatbot, history, extensions, file_type_desc):
    """
        检测输入参数并搜集需要处理的文件清单，出错时在界面上给出提示。
        file_type_desc: 找不到文件时提示的文件类型描述，例如'python'、'.docx或doc'
        返回(project_folder, file_manifest)，失败时返回(None, None)，此时调用方应当立即结束。
    """
    if os.path.exists(txt):
        project_folder = txt
    else:
        if txt == "": txt = '空空如也的输入栏'
        report_execption(chatbot, history, a=f"解析项目: {txt}", b=f"找不到本地项目或无权访问: {txt}")
        yield chatbot, history, NORMAL
        return None, None

    file_manifest = glob_file_manifest(project_folder, extensions)
    if len(file_manifest) == 0:
        report_execption(chatbot, history, a=f"解析项目: {txt}", b=f"找不到任何{file_type_desc}文件: {txt}")
        yield chatbot, history, NORMAL
        return None, None
    return project_folder, file_manifest


def request_gpt_and_update_ui(i_say, i_say_show_user, chatbot, history,
                             top_p, temperature, gpt_history=None, sleep_seconds=0):
    """
        向gpt提问的标准流程：先显示提问、等待回复（带超时倒计时）、把回复显示到界面并记入history。
        i_say: 实际送给gpt的输入
        i_say_show_user: 显示在界面上的输入
        gpt_history: 作为gpt上下文的对话历史，默认不携带历史
        sleep_seconds: 回复之后的等待时间，用于降低请求频率
        返回gpt的回复。
    """
    if gpt_history is None: gpt_history = []
    chatbot.append((i_say_show_user, WAITING_GPT))
    yield chatbot, history, NORMAL

    gpt_say = yield from predict_no_ui_but_counting_down(
        i_say, i_say_show_user, chatbot, top_p, temperature, history=gpt_history)

    chatbot[-1] = (i_say_show_user, gpt_say)
    history.append(i_say_show_user); history.append(gpt_say)
    yield chatbot, history, NORMAL
    if sleep_seconds > 0: time.sleep(sleep_seconds)
    return gpt_say


def write_history_to_file_and_notify(chatbot, history, question="完成了吗？", extra_note=''):
    """
        把history写入报告文件，并把报告路径显示到界面上。
    """
    res = write_results_to_file(history)
    chatbot.append((question, res + extra_note))
    yield chatbot, history, NORMAL


def read_text_file(file_path):
    """
        以utf-8读取纯文本文件。
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def summarize_file_manifest(file_manifest, project_folder, top_p, temperature, chatbot, history,
                            file_prompt, show_prompt, first_file_prefix='', final_prompt=None,
                            read_file_content=read_text_file, index_offset=0,
                            sleep_seconds=2, write_report=True, report_extra_note=''):
    """
        逐个文件向gpt提问，最后（可选）要求gpt对全部文件做一次总结，并把结果写入报告文件。

        file_prompt: 送给gpt的提问模板，可用{file_name}和{file_content}占位
        show_prompt: 显示在界面上的提问模板，可用{index}、{total}和{file_path}占位
        first_file_prefix: 只加在第一个文件提问前面的引导语
        final_prompt: 总结提问的模板，可用{all_file}和{file_manifest}占位；为None时不做总结
        read_file_content: 读取单个文件内容的函数，默认按utf-8读取纯文本
        index_offset: 界面上显示的文件序号偏移量
    """
    print('begin analysis on:', file_manifest)
    for index, fp in enumerate(file_manifest):
        file_content = read_file_content(fp)
        prefix = first_file_prefix if index == 0 else ""
        i_say = prefix + file_prompt.format(
            file_name=os.path.relpath(fp, project_folder), file_content=file_content)
        i_say_show_user = prefix + show_prompt.format(
            index=index + index_offset, total=len(file_manifest), file_path=os.path.abspath(fp))
        yield from request_gpt_and_update_ui(i_say, i_say_show_user, chatbot, history,
                                             top_p, temperature, sleep_seconds=sleep_seconds)

    if final_prompt is not None:
        all_file = ', '.join([os.path.relpath(fp, project_folder) for fp in file_manifest])
        i_say = final_prompt.format(all_file=all_file, file_manifest=file_manifest)
        yield from request_gpt_and_update_ui(i_say, i_say, chatbot, history,
                                             top_p, temperature, gpt_history=history)

    if write_report:
        yield from write_history_to_file_and_notify(chatbot, history, extra_note=report_extra_note)


PAPER_FILE_PROMPT = '请对下面的文章片段用中文做一个概述，文件名是{file_name}，文章内容是 ```{file_content}```'
PAPER_SHOW_PROMPT = '[{index}/{total}] 请对下面的文章片段做一个概述: {file_path}'
PAPER_FIRST_PREFIX = "接下来请你逐文件分析下面的论文文件，概括其内容"
PAPER_FINAL_PROMPT = '根据以上你自己的分析，对全文进行概括，用学术性语言写一段中文摘要，然后再写一段英文摘要（包括{all_file}）。'


def summarize_papers(file_manifest, project_folder, top_p, temperature, chatbot, history,
                     read_file_content=read_text_file):
    """
        论文类插件（tex/pdf/docx）的公共流程：逐个文件概述，最后写中英文摘要。
        read_file_content: 读取单个文件内容的函数，不同格式的论文只需替换它
    """
    yield from summarize_file_manifest(
        file_manifest, project_folder, top_p, temperature, chatbot, history,
        file_prompt=PAPER_FILE_PROMPT,
        show_prompt=PAPER_SHOW_PROMPT,
        first_file_prefix=PAPER_FIRST_PREFIX,
        final_prompt=PAPER_FINAL_PROMPT,
        read_file_content=read_file_content)


def extract_code_block_carefully(txt):
    """
        取出gpt回复中的代码块内容，去掉开头和结尾的```。
    """
    splitted = txt.split('```')
    n_code_block_seg = len(splitted) - 1
    if n_code_block_seg <= 1: return txt
    # 剩下的情况都开头除去 ``` 结尾除去一次 ```
    txt_out = '```'.join(splitted[1:-1])
    return txt_out


def breakdown_txt_to_satisfy_token_limit(txt, limit, must_break_at_empty_line=True):
    """
        把长文本切分为若干满足token限制的片段。
    """
    from transformers import GPT2TokenizerFast
    tokenizer = GPT2TokenizerFast.from_pretrained("gpt2")
    get_token_cnt = lambda txt: len(tokenizer(txt)["input_ids"])
    def cut(txt_tocut, must_break_at_empty_line): # 递归
        if get_token_cnt(txt_tocut) <= limit:
            return [txt_tocut]
        else:
            lines = txt_tocut.split('\n')
            estimated_line_cut = limit / get_token_cnt(txt_tocut)  * len(lines)
            estimated_line_cut = int(estimated_line_cut)
            for cnt in reversed(range(estimated_line_cut)):
                if must_break_at_empty_line:
                    if lines[cnt] != "": continue
                prev = "\n".join(lines[:cnt])
                post = "\n".join(lines[cnt:])
                if get_token_cnt(prev) < limit: break
            if cnt == 0:
                raise RuntimeError("存在一行极长的文本！")
            # 列表递归接龙
            result = [prev]
            result.extend(cut(post, must_break_at_empty_line))
            return result
    try:
        return cut(txt, must_break_at_empty_line=True)
    except RuntimeError:
        return cut(txt, must_break_at_empty_line=False)


def break_txt_into_half_at_some_linebreak(txt):
    """
        在中间的某个换行处把文本切成两半。
    """
    lines = txt.split('\n')
    n_lines = len(lines)
    pre = lines[:(n_lines//2)]
    post = lines[(n_lines//2):]
    return "\n".join(pre), "\n".join(post)


def sanitize_filename(name):
    """
        把文本中不适合作为文件名的字符替换掉。
    """
    return name.replace('?', '？')\
        .replace(':', '：')\
        .replace('\"', '“')\
        .replace('\n', '')\
        .replace('  ', ' ')\
        .replace('  ', ' ')
