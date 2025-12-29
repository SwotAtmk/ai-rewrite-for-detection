# -*- coding:utf-8 -*-
import json
import time
from loguru import logger


class RetryAgain:
    def __init__(self, function_body, stop_sign_type):
        self.function_body = function_body
        self.stop_sign = stop_sign_type

    @staticmethod
    def judge_format(input_content):
        try:
            if isinstance(input_content, dict):
                return input_content
            elif isinstance(json.loads(input_content), dict):
                return json.loads(input_content)
        except TypeError:
            return False

    def retry(self, retry_num=None):
        if retry_num:
            retry_num = retry_num
        else:
            retry_num = 15
        count_num = 0
        if isinstance(self.stop_sign, bool):
            result_content = self.function_body
        elif self.stop_sign == 'dict':
            result_content = self.function_body
            while True:
                logger.debug(f'代码重试次数: {count_num}')
                count_num += 1
                if not isinstance(self.judge_format(result_content), bool):
                    return result_content
                elif count_num == retry_num:
                    assert False, '超出重试次数'
                time.sleep(1)


if __name__ == '__main__':
    def test(x):
        return 1


    a = 1

    res = RetryAgain(test(a), 'dict').retry(retry_num=3)
    print(res)
