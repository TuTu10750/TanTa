package com.yunbao.common.http;
public interface IHttpRequest {
    IHttpRequest params(String key, Object value);
    void execute(HttpCallback cb);
}
