from toolbox import CatchException
from crazy_functions.crazy_utils import prepare_file_manifest, summarize_file_manifest


def 生成函数注释(file_manifest, project_folder, top_p, temperature, chatbot, history, systemPromptTxt):
    yield from summarize_file_manifest(
        file_manifest, project_folder, top_p, temperature, chatbot, history,
        file_prompt='请对下面的程序文件做一个概述，并对文件中的所有函数生成注释，使用markdown表格输出结果，'
                    '文件名是{file_name}，文件内容是 ```{file_content}```',
        show_prompt='[{index}/{total}] 请对下面的程序文件做一个概述，并对文件中的所有函数生成注释: {file_path}')


@CatchException
def 批量生成函数注释(txt, top_p, temperature, chatbot, history, systemPromptTxt, WEB_PORT):
    history = []    # 清空历史，以免输入溢出
    project_folder, file_manifest = yield from prepare_file_manifest(
        txt, chatbot, history, extensions=['py', 'cpp'], file_type_desc='.tex')
    if file_manifest is None: return
    yield from 生成函数注释(file_manifest, project_folder, top_p, temperature, chatbot, history, systemPromptTxt)
