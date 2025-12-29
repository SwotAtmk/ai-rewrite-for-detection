# -*- coding:utf-8 -*-
import asyncio
import os
import time
import json
from loguru import logger
from LLmGenerateFunction.asyncio_curl import CurlAsyncFunction
from tools import curl, getSign


class LLmModelBase:
    def __init__(self):
        self.url = 'http://api.openai.dashixiezuo.com'
        self.headers = {"content-type": "application/json"}

    def SignFunction(self, data_dict):
        data_dict['appid'] = os.getenv('APPID')
        data_dict['secret_key'] = os.getenv('SECRET_KEY')
        data_dict['time'] = int(time.time())
        data_dict['sign'] = getSign(data_dict)
        del data_dict['secret_key']
        return data_dict

    def generate(self, **args):
        data = self.SignFunction(args)
        generate_result = curl(self.url + args['url_path'], method='POST', data=json.dumps(data), headers=self.headers,
                               stream=False)
        if generate_result['code'] == 200:
            return generate_result['data']
        else:
            logger.error('总台接口调用失败！' + str(generate_result) + 'question:' + args['question'])
            return False

    async def async_generate(self, **args):
        data = self.SignFunction(args)
        generate_result = await (CurlAsyncFunction(input_url=self.url + args['url_path'], input_data=json.dumps(data)).
                                 async_curl())
        if generate_result['code'] == 200:
            return generate_result['data']
        else:
            logger.error('总台接口调用失败！' + str(generate_result) + 'question:' + args['question'])
            return False
