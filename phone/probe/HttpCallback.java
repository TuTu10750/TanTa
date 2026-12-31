package com.yunbao.common.http;
public abstract class HttpCallback {
    public abstract void onSuccess(int code, String msg, String[] info);
    public void onError() {}
}
