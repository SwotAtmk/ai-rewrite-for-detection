import json
import aiohttp
import asyncio
import time
from loguru import logger


class CurlAsyncFunction:
    def __init__(self, input_url, input_data, model_type=None):
        self.input_url = input_url
        self.input_data = input_data
        self.headers = {
            "content-type": "application/json"
        }

    async def send_post_request(self, session, url, data):
        async with session.post(url, data=json.dumps(data), headers=self.headers,
                                timeout=1000) as response:
            return await response.text()

    @staticmethod
    def input_covert(url_data, requests_data):
        if isinstance(requests_data, str):
            requests_data = json.loads(requests_data)
        if isinstance(url_data, str) and isinstance(requests_data, dict):
            urls_list = [url_data]
            request_data_list = [requests_data]
        elif isinstance(url_data, list) and isinstance(requests_data, list):
            urls_list = url_data
            request_data_list = requests_data
        else:
            assert False, '请求格式错误'
        return urls_list, request_data_list

    async def async_curl(self):
        async with aiohttp.ClientSession() as session:
            tasks = []
            urls_list, data_list = self.input_covert(self.input_url, self.input_data)
            for url, d in zip(urls_list, data_list):
                task = asyncio.create_task(self.send_post_request(session, url, d))
                tasks.append(task)

            responses = await asyncio.gather(*tasks)
            return json.loads(responses[0])

