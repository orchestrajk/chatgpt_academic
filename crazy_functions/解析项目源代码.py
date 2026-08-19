import glob

from toolbox import CatchException
from crazy_functions.crazy_utils import prepare_file_manifest, summarize_file_manifest

SOURCE_FILE_PROMPT = '请对下面的程序文件做一个概述文件名是{file_name}，文件代码是 ```{file_content}```'
SOURCE_SHOW_PROMPT = '[{index}/{total}] 请对下面的程序文件做一个概述: {file_path}'
SOURCE_FINAL_PROMPT = '根据以上你自己的分析，对程序的整体功能和构架做出概括。然后用一张markdown表格整理每个文件的功能（包括{all_file}）。'


def 解析源代码(file_manifest, project_folder, top_p, temperature, chatbot, history, systemPromptTxt):
    yield from summarize_file_manifest(
        file_manifest, project_folder, top_p, temperature, chatbot, history,
        file_prompt=SOURCE_FILE_PROMPT,
        show_prompt=SOURCE_SHOW_PROMPT,
        first_file_prefix="接下来请你逐文件分析下面的工程",
        final_prompt=SOURCE_FINAL_PROMPT)


def 解析一个项目(txt, top_p, temperature, chatbot, history, systemPromptTxt, extensions, file_type_desc):
    """
        各个语言的项目解析插件的公共流程：检查输入路径、搜集文件清单、逐文件解析。
    """
    history = []    # 清空历史，以免输入溢出
    project_folder, file_manifest = yield from prepare_file_manifest(
        txt, chatbot, history, extensions=extensions, file_type_desc=file_type_desc)
    if file_manifest is None: return
    yield from 解析源代码(file_manifest, project_folder, top_p, temperature, chatbot, history, systemPromptTxt)


@CatchException
def 解析项目本身(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    history = []    # 清空历史，以免输入溢出
    file_manifest = [f for f in glob.glob('./*.py') if ('test_project' not in f) and ('gpt_log' not in f)] + \
                    [f for f in glob.glob('./crazy_functions/*.py') if ('test_project' not in f) and ('gpt_log' not in f)]
    yield from summarize_file_manifest(
        file_manifest, project_folder='.', top_p=top_p, temperature=temperature, chatbot=chatbot, history=history,
        file_prompt=SOURCE_FILE_PROMPT,
        show_prompt=SOURCE_SHOW_PROMPT,
        first_file_prefix="接下来请你分析自己的程序构成，别紧张，",
        final_prompt='根据以上你自己的分析，对程序的整体功能和构架做出概括。然后用一张markdown表格整理每个文件的功能（包括{file_manifest}）。')


@CatchException
def 解析一个Python项目(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    yield from 解析一个项目(txt, top_p, temperature, chatbot, history, systemPromptTxt,
                        extensions=['py'], file_type_desc='python')


@CatchException
def 解析一个C项目的头文件(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    yield from 解析一个项目(txt, top_p, temperature, chatbot, history, systemPromptTxt,
                        extensions=['h', 'hpp'], file_type_desc='.h头')


@CatchException
def 解析一个C项目(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    yield from 解析一个项目(txt, top_p, temperature, chatbot, history, systemPromptTxt,
                        extensions=['h', 'cpp', 'hpp', 'c'], file_type_desc='.h头')


@CatchException
def 解析一个Java项目(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    yield from 解析一个项目(txt, top_p, temperature, chatbot, history, systemPromptTxt,
                        extensions=['java', 'jar', 'xml', 'sh'], file_type_desc='java')


@CatchException
def 解析一个Rect项目(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    yield from 解析一个项目(txt, top_p, temperature, chatbot, history, systemPromptTxt,
                        extensions=['ts', 'tsx', 'json', 'js', 'jsx'], file_type_desc='Rect')


@CatchException
def 解析一个Golang项目(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    yield from 解析一个项目(txt, top_p, temperature, chatbot, history, systemPromptTxt,
                        extensions=['go'], file_type_desc='golang')
