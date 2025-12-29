from LLmGenerateFunction.model_generation import LLmModelBase
import traceback
from loguru import logger


async def LLmAsyncGeneration(prompt_text, llm_model_type, index=0, additional_type=None):
    try:
        llm_model_result = await LLmModelBase().async_generate(question=prompt_text, model=llm_model_type, url_path='/api/tx_matrix/rewrite')
        if isinstance(llm_model_result, dict) and 'result' in list(llm_model_result.keys()):
            if additional_type:
                return {f'{additional_type}_prompt': prompt_text, f'index': index,
                        f'{additional_type}_content': llm_model_result['result']}
            return {'prompt': prompt_text, 'index': index, 'content': llm_model_result['result']}
        else:
            logger.error(f'{llm_model_type}接口返回False，键不存在', 'err', 500)
            return False
    except Exception as e:
        logger.error(e)
        logger.error(traceback.format_exc())
        return False

