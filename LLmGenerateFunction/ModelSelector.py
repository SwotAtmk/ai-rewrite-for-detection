# -*- coding:utf-8 -*-
import asyncio

from LLmGenerateFunction.generate_function import *
from loguru import logger

from retry_function import RetryAgain


class SelectModelBase:
    def __init__(self, prompt_text, model_type):
        self.prompt_text = prompt_text
        self.model_type = model_type
        """
        model_type : 'gpt3.5', 'gpt3.5-16k', 'gpt4', 'GLM-3-Turbo', 'GLM-4', 'qwen-max','qwen-plus',
        'abab6-chat','abab5.5-chat', 'Doubao-pro-128k', 'Doubao-pro-32k', 'baidu'
        """

    async def async_model_generation_type(self, prompt_text, additional_type, index=0):
        self.prompt_text = prompt_text
        model_result = await LLmAsyncGeneration(prompt_text, self.model_type, index=index,
                                                additional_type=additional_type)
        return model_result

    async def AsyncGeneration(self, prompt_text, additional_type, index=0, semaphore=None):
        if semaphore:
            async with semaphore:
                try:
                    model_result = await asyncio.wait_for(self.async_model_generation_type(prompt_text, additional_type, index),
                                                          timeout=1000)
                except asyncio.TimeoutError:
                    model_result = await asyncio.wait_for(self.async_model_generation_type(prompt_text, additional_type, index),
                                                          timeout=1000)
                    logger.error(prompt_text)
                    logger.error('超时了')
                except Exception as e:
                    logger.debug(e)
                    model_result = await asyncio.wait_for(self.async_model_generation_type(prompt_text, additional_type, index),
                                                          timeout=1000)
                if isinstance(model_result, bool):
                    final_result = RetryAgain(
                        await asyncio.wait_for(self.async_model_generation_type(prompt_text, additional_type, index),
                                               timeout=1000),
                        'dict').retry()
                else:
                    final_result = model_result
                return final_result
        else:
            try:
                model_result = await asyncio.wait_for(self.async_model_generation_type(prompt_text, additional_type, index),
                                                      timeout=1000)
            except asyncio.TimeoutError:
                model_result = await asyncio.wait_for(self.async_model_generation_type(prompt_text, additional_type, index),
                                                      timeout=1000)
                logger.error(prompt_text)
                logger.error('超时了')
            except Exception as e:
                logger.debug(e)
                model_result = await asyncio.wait_for(self.async_model_generation_type(prompt_text, additional_type, index),
                                                      timeout=1000)
            if isinstance(model_result, bool):
                final_result = RetryAgain(
                    await asyncio.wait_for(self.async_model_generation_type(prompt_text, additional_type, index),
                                           timeout=1000),
                    'dict').retry()
            else:
                final_result = model_result
            return final_result


    @staticmethod
    async def async_iter(the_list):
        for idx, item in enumerate(the_list):
            yield idx, item

    async def task(self, additional_type, is_semaphore=None):
        tasks = []
        if isinstance(self.prompt_text, str):
            self.prompt_text = [[self.prompt_text, 0]]
        elif isinstance(self.prompt_text, dict):
            self.prompt_text = [[self.prompt_text[prompt_key], prompt_key] for prompt_key in self.prompt_text]
        elif isinstance(self.prompt_text, list):
            self.prompt_text = [[prompt_text, prompt_index] for prompt_index, prompt_text in
                                enumerate(self.prompt_text)]
        else:
            assert False, '输入格式不支持'
        if not is_semaphore:
            for prompt_index, prompt_text in enumerate(self.prompt_text):
                if isinstance(self.prompt_text, list):
                    prompt = prompt_text[0]
                    content_index = prompt_text[1]
                    task = asyncio.ensure_future(self.AsyncGeneration(prompt, additional_type, content_index))
                tasks.append(task)
        else:
            semaphore = asyncio.Semaphore(is_semaphore)
            logger.debug(semaphore)
            for prompt_index, prompt_text in enumerate(self.prompt_text):
                if isinstance(self.prompt_text, list):
                    prompt = prompt_text[0]
                    content_index = prompt_text[1]
                    task = asyncio.ensure_future(self.AsyncGeneration(prompt, additional_type, content_index, semaphore))
                tasks.append(task)
        texts = await asyncio.gather(*tasks, return_exceptions=True)
        return texts

    def async_main(self, additional_type):
        loop = asyncio.get_event_loop()
        the_result = loop.run_until_complete(self.task(additional_type))
        return the_result

