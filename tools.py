import json
import os
import re
import time
import urllib
import hashlib

import requests


def is_chinese(strs):
    def chinese_ratio(text):
        chinese_pattern = re.compile(
            '[\u4e00-\u9fa5|\u3002|\uff1f|\uff01|\uff0c|\u3001|\uff1b|\uff1a|\u201c|\u201d|\u2018|\u2019|\uff08|\uff09|\u300a|\u300b|\u3008|\u3009|\u3010|\u3011|\u300e|\u300f|\u300c|\u300d|\ufe43|\ufe44|\u3014|\u3015|\u2026|\u2014|\uff5e|\ufe4f|\uffe5]')  # 匹配中文字符的正则表达式

        chinese_count = len(chinese_pattern.findall(text))
        total_count = len(text)

        if total_count == 0:
            return 0, 0
        else:
            chinese_ratio = chinese_count / total_count
            return chinese_ratio, total_count

    chinese_ratio, total_count = chinese_ratio(strs)
    if chinese_ratio >= 0.25:
        return True
    else:
        return False

def url_encoder(params):
    g_encode_params = {}

    def _encode_params(params, p_key=None):
        encode_params = {}
        if isinstance(params, dict):
            for key in params:
                encode_key = '{}[{}]'.format(p_key, key)
                encode_params[encode_key] = params[key]
        elif isinstance(params, (list, tuple)):
            for offset, value in enumerate(params):
                encode_key = '{}[{}]'.format(p_key, offset)
                encode_params[encode_key] = value
        else:
            g_encode_params[p_key] = params
        for key in encode_params:
            value = encode_params[key]
            _encode_params(value, key)
    if isinstance(params, dict):
        for key in params:
            _encode_params(params[key], key)
    return urllib.parse.urlencode(g_encode_params)


def MD5(str_text):
    """
    :param str_text: 需要加密的字符串
    :return: 加密完成的密文
    """
    md = hashlib.md5()
    md.update(str_text.encode(encoding='utf-8'))
    return md.hexdigest()


def getSign(map_dict: dict):
    """
    :param map_dict: 接口的请求数据
    :return: 签名
    """
    dataN = {k:map_dict[k] for k in sorted(map_dict)}
    params = url_encoder(dataN)
    sign_info = MD5(params)
    return sign_info


def getSginFun(data):
    data['appid'] = os.getenv('APPID')
    data['secret_key'] = os.getenv('SECRET_KEY')

    data['time'] = int(time.time())
    data['sign'] = getSign(data)
    del data['secret_key']
    return data


def check_api(text, model):
    data = {"text": text, 'check_model': model}
    data = getSginFun(data)
    response = post("/api/aigc_check", data=json.dumps(data), content_type='application/json')
    rdata = json.loads(response.text)
    return rdata


def post(url, data,headers={},content_type='application/json',stream=False):
    headers['content-type'] = content_type
    base_url = os.getenv('BASE_URL')
    return requests.post(base_url + url, data=data, headers=headers, stream=stream)


def curl(myurl, method='GET', data={}, proxies={},headers={},timeout=600,stream=False,is_res=False):
    try:
        if method == 'GET':
            res = requests.get(myurl, proxies=proxies, timeout=timeout,headers=headers)
        elif method == 'POST':
            res = requests.post(myurl, data=data, proxies=proxies, timeout=timeout,headers=headers,stream=stream)
        else:
            raise Exception("Request mode does not exist!")
    except Exception as e:
        return str(e)

    if res.status_code != 200:
        return res

    if is_res or stream:
        return res
    return json.loads(res.text)