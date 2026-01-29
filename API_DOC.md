# 微信支付API接口文档

> 基于微信支付V3版本API，使用FastAPI框架实现

**Base URL**: `http://your-domain.com`

**API文档**: `http://your-domain.com/docs` (Swagger UI)

---

## 目录

1. [通用说明](#通用说明)
2. [支付下单接口](#支付下单接口)
   - [JSAPI下单](#1-jsapi下单)
   - [Native下单（扫码支付）](#2-native下单扫码支付)
   - [H5下单](#3-h5下单)
   - [APP下单](#4-app下单)
3. [订单管理接口](#订单管理接口)
   - [查询订单](#5-查询订单)
   - [关闭订单](#6-关闭订单)
4. [退款接口](#退款接口)
   - [申请退款](#7-申请退款)
   - [查询退款](#8-查询退款)
5. [回调通知接口](#回调通知接口)
   - [支付结果通知](#9-支付结果通知)
   - [退款结果通知](#10-退款结果通知)
6. [错误码说明](#错误码说明)
7. [前端调用示例](#前端调用示例)

---

## 通用说明

### 请求格式

- **Content-Type**: `application/json`
- **字符编码**: UTF-8

### 响应格式

所有接口统一返回以下基础结构：

```json
{
  "success": true,
  "message": "操作成功",
  // ... 其他业务字段
}
```

### 金额单位

所有金额单位均为 **分**（如 1元 = 100分）

### 订单号规则

- **商户订单号** (`out_trade_no`): 1-32位字符，建议使用时间戳+随机数
- **商户退款单号** (`out_refund_no`): 1-64位字符

---

## 支付下单接口

### 1. JSAPI下单

用于微信内H5支付、小程序支付场景。

**请求**

```
POST /api/wechat/pay/jsapi
```

**请求参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| out_trade_no | string | 是 | 商户订单号，1-32位 |
| total_amount | int | 是 | 订单金额（单位：分） |
| description | string | 是 | 商品描述，1-127位 |
| openid | string | 是 | 用户在商户appid下的唯一标识 |
| attach | string | 否 | 附加数据，回调时原样返回，最长128位 |
| time_expire | string | 否 | 订单失效时间，格式：`yyyy-MM-DDTHH:mm:ss+TIMEZONE` |

**请求示例**

```json
{
  "out_trade_no": "ORDER20240101120000001",
  "total_amount": 100,
  "description": "测试商品",
  "openid": "oUpF8uMuAJO_M2pxb1Q9zNjWeS6o",
  "attach": "自定义数据",
  "time_expire": "2024-01-01T13:00:00+08:00"
}
```

**响应参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| success | bool | 是否成功 |
| message | string | 消息 |
| prepay_id | string | 预支付交易会话标识 |
| pay_params | object | 前端调起支付所需参数 |

**响应示例**

```json
{
  "success": true,
  "message": "下单成功",
  "prepay_id": "wx201410272009395522657a690389285100",
  "pay_params": {
    "appId": "wxd678efh567hg6787",
    "timeStamp": "1704067200",
    "nonceStr": "5K8264ILTKCH16CQ2502SI8ZNMTM67VS",
    "package": "prepay_id=wx201410272009395522657a690389285100",
    "signType": "RSA",
    "paySign": "oR9d8PuhnIc+YZ8cBHFCwfgpaK9gd7vaRvkYD7rthRAZ..."
  }
}
```

---

### 2. Native下单（扫码支付）

生成支付二维码，用户使用微信扫码支付。

**请求**

```
POST /api/wechat/pay/native
```

**请求参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| out_trade_no | string | 是 | 商户订单号 |
| total_amount | int | 是 | 订单金额（单位：分） |
| description | string | 是 | 商品描述 |
| attach | string | 否 | 附加数据 |
| time_expire | string | 否 | 订单失效时间 |

**请求示例**

```json
{
  "out_trade_no": "ORDER20240101120000002",
  "total_amount": 100,
  "description": "测试商品"
}
```

**响应参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| success | bool | 是否成功 |
| message | string | 消息 |
| code_url | string | 二维码链接，可生成二维码供用户扫描 |

**响应示例**

```json
{
  "success": true,
  "message": "下单成功",
  "code_url": "weixin://wxpay/bizpayurl?pr=p4lpSuKzz"
}
```

---

### 3. H5下单

用于手机浏览器支付场景（非微信内浏览器）。

**请求**

```
POST /api/wechat/pay/h5
```

**请求参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| out_trade_no | string | 是 | 商户订单号 |
| total_amount | int | 是 | 订单金额（单位：分） |
| description | string | 是 | 商品描述 |
| payer_client_ip | string | 是 | 用户客户端IP |
| h5_type | string | 否 | 场景类型：`iOS`、`Android`、`Wap`，默认`Wap` |
| attach | string | 否 | 附加数据 |
| time_expire | string | 否 | 订单失效时间 |

**请求示例**

```json
{
  "out_trade_no": "ORDER20240101120000003",
  "total_amount": 100,
  "description": "测试商品",
  "payer_client_ip": "14.23.150.211",
  "h5_type": "Wap"
}
```

**响应参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| success | bool | 是否成功 |
| message | string | 消息 |
| h5_url | string | 支付跳转链接，前端需跳转此链接完成支付 |

**响应示例**

```json
{
  "success": true,
  "message": "下单成功",
  "h5_url": "https://wx.tenpay.com/cgi-bin/mmpayweb-bin/checkmweb?prepay_id=wx2016121516420242444321ca0631331346&package=1037687096"
}
```

**注意**: H5支付需要在跳转链接后添加 `redirect_url` 参数指定支付完成后的回跳页面：

```
h5_url + "&redirect_url=" + encodeURIComponent("https://your-site.com/pay/result")
```

---

### 4. APP下单

用于APP内支付场景。

**请求**

```
POST /api/wechat/pay/app
```

**请求参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| out_trade_no | string | 是 | 商户订单号 |
| total_amount | int | 是 | 订单金额（单位：分） |
| description | string | 是 | 商品描述 |
| attach | string | 否 | 附加数据 |
| time_expire | string | 否 | 订单失效时间 |

**请求示例**

```json
{
  "out_trade_no": "ORDER20240101120000004",
  "total_amount": 100,
  "description": "测试商品"
}
```

**响应参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| success | bool | 是否成功 |
| message | string | 消息 |
| prepay_id | string | 预支付交易会话标识 |
| pay_params | object | APP调起支付所需参数 |

**响应示例**

```json
{
  "success": true,
  "message": "下单成功",
  "prepay_id": "wx201410272009395522657a690389285100",
  "pay_params": {
    "appid": "wxd678efh567hg6787",
    "partnerid": "1230000109",
    "prepayid": "wx201410272009395522657a690389285100",
    "package": "Sign=WXPay",
    "noncestr": "5K8264ILTKCH16CQ2502SI8ZNMTM67VS",
    "timestamp": "1704067200",
    "sign": "oR9d8PuhnIc+YZ8cBHFCwfgpaK9gd7vaRvkYD7rthRAZ..."
  }
}
```

---

## 订单管理接口

### 5. 查询订单

根据商户订单号查询订单状态。

**请求**

```
GET /api/wechat/pay/order/{out_trade_no}
```

**路径参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| out_trade_no | string | 是 | 商户订单号 |

**响应参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| success | bool | 是否成功 |
| message | string | 消息 |
| trade_state | string | 交易状态（见下表） |
| trade_state_desc | string | 交易状态描述 |
| transaction_id | string | 微信支付订单号 |
| out_trade_no | string | 商户订单号 |
| amount | object | 订单金额信息 |
| payer | object | 支付者信息 |
| success_time | string | 支付完成时间 |

**交易状态说明**

| 状态值 | 说明 |
|--------|------|
| SUCCESS | 支付成功 |
| REFUND | 转入退款 |
| NOTPAY | 未支付 |
| CLOSED | 已关闭 |
| REVOKED | 已撤销（仅付款码支付会返回） |
| USERPAYING | 用户支付中（仅付款码支付会返回） |
| PAYERROR | 支付失败（仅付款码支付会返回） |

**响应示例**

```json
{
  "success": true,
  "message": "查询成功",
  "trade_state": "SUCCESS",
  "trade_state_desc": "支付成功",
  "transaction_id": "1217752501201407033233368018",
  "out_trade_no": "ORDER20240101120000001",
  "amount": {
    "total": 100,
    "payer_total": 100,
    "currency": "CNY",
    "payer_currency": "CNY"
  },
  "payer": {
    "openid": "oUpF8uMuAJO_M2pxb1Q9zNjWeS6o"
  },
  "success_time": "2024-01-01T12:05:30+08:00"
}
```

---

### 6. 关闭订单

关闭未支付的订单。

**请求**

```
POST /api/wechat/pay/order/{out_trade_no}/close
```

**路径参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| out_trade_no | string | 是 | 商户订单号 |

**响应示例**

```json
{
  "success": true,
  "message": "订单已关闭"
}
```

---

## 退款接口

### 7. 申请退款

对已支付的订单申请退款。

**请求**

```
POST /api/wechat/pay/refund
```

**请求参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| out_trade_no | string | 是 | 原商户订单号 |
| out_refund_no | string | 是 | 商户退款单号，需保证唯一 |
| refund_amount | int | 是 | 退款金额（单位：分） |
| total_amount | int | 是 | 原订单金额（单位：分） |
| reason | string | 否 | 退款原因，最长80位 |

**请求示例**

```json
{
  "out_trade_no": "ORDER20240101120000001",
  "out_refund_no": "REFUND20240101130000001",
  "refund_amount": 50,
  "total_amount": 100,
  "reason": "用户申请退款"
}
```

**响应参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| success | bool | 是否成功 |
| message | string | 消息 |
| refund_id | string | 微信支付退款单号 |
| out_refund_no | string | 商户退款单号 |
| status | string | 退款状态 |
| channel | string | 退款资金来源 |

**退款状态说明**

| 状态值 | 说明 |
|--------|------|
| SUCCESS | 退款成功 |
| CLOSED | 退款关闭 |
| PROCESSING | 退款处理中 |
| ABNORMAL | 退款异常 |

**响应示例**

```json
{
  "success": true,
  "message": "退款申请成功",
  "refund_id": "50000000382019052709732678859",
  "out_refund_no": "REFUND20240101130000001",
  "status": "PROCESSING",
  "channel": "ORIGINAL"
}
```

---

### 8. 查询退款

根据商户退款单号查询退款状态。

**请求**

```
GET /api/wechat/pay/refund/{out_refund_no}
```

**路径参数**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| out_refund_no | string | 是 | 商户退款单号 |

**响应参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| success | bool | 是否成功 |
| message | string | 消息 |
| refund_id | string | 微信支付退款单号 |
| out_refund_no | string | 商户退款单号 |
| status | string | 退款状态 |
| success_time | string | 退款成功时间 |
| amount | object | 金额信息 |

**响应示例**

```json
{
  "success": true,
  "message": "查询成功",
  "refund_id": "50000000382019052709732678859",
  "out_refund_no": "REFUND20240101130000001",
  "status": "SUCCESS",
  "success_time": "2024-01-01T13:10:00+08:00",
  "amount": {
    "total": 100,
    "refund": 50,
    "payer_total": 100,
    "payer_refund": 50
  }
}
```

---

## 回调通知接口

### 9. 支付结果通知

微信支付成功后，微信服务器会主动调用此接口通知支付结果。

**请求**

```
POST /api/wechat/pay/notify
```

**说明**

此接口由微信服务器调用，商户无需主动调用。回调数据会自动解密并处理。

**微信回调请求体示例**

```json
{
  "id": "EV-2018022511223320873",
  "create_time": "2024-01-01T12:05:30+08:00",
  "resource_type": "encrypt-resource",
  "event_type": "TRANSACTION.SUCCESS",
  "summary": "支付成功",
  "resource": {
    "original_type": "transaction",
    "algorithm": "AEAD_AES_256_GCM",
    "ciphertext": "...",
    "associated_data": "...",
    "nonce": "..."
  }
}
```

**解密后的数据结构**

```json
{
  "mchid": "1230000109",
  "appid": "wxd678efh567hg6787",
  "out_trade_no": "ORDER20240101120000001",
  "transaction_id": "1217752501201407033233368018",
  "trade_type": "JSAPI",
  "trade_state": "SUCCESS",
  "trade_state_desc": "支付成功",
  "bank_type": "CMC",
  "attach": "自定义数据",
  "success_time": "2024-01-01T12:05:30+08:00",
  "payer": {
    "openid": "oUpF8uMuAJO_M2pxb1Q9zNjWeS6o"
  },
  "amount": {
    "total": 100,
    "payer_total": 100,
    "currency": "CNY",
    "payer_currency": "CNY"
  }
}
```

**响应**

成功时返回：

```json
{
  "code": "SUCCESS",
  "message": "成功"
}
```

---

### 10. 退款结果通知

退款状态改变后，微信服务器会主动调用此接口通知退款结果。

**请求**

```
POST /api/wechat/pay/refund/notify
```

**解密后的数据结构**

```json
{
  "mchid": "1230000109",
  "out_trade_no": "ORDER20240101120000001",
  "transaction_id": "1217752501201407033233368018",
  "out_refund_no": "REFUND20240101130000001",
  "refund_id": "50000000382019052709732678859",
  "refund_status": "SUCCESS",
  "success_time": "2024-01-01T13:10:00+08:00",
  "amount": {
    "total": 100,
    "refund": 50,
    "payer_total": 100,
    "payer_refund": 50
  }
}
```

---

## 错误码说明

### HTTP状态码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 签名验证失败 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 500 | 系统错误 |

### 业务错误码

| 错误码 | 说明 |
|--------|------|
| PARAM_ERROR | 参数错误 |
| OUT_TRADE_NO_USED | 商户订单号重复 |
| ORDER_NOT_EXIST | 订单不存在 |
| ORDER_CLOSED | 订单已关闭 |
| ORDER_PAID | 订单已支付 |
| OPENID_MISMATCH | openid与appid不匹配 |
| INVALID_REQUEST | 无效请求 |
| SIGN_ERROR | 签名错误 |
| FREQUENCY_LIMITED | 频率限制 |
| REFUND_NOT_EXIST | 退款单不存在 |
| NOT_ENOUGH | 余额不足 |

**错误响应示例**

```json
{
  "success": false,
  "message": "商户订单号重复",
  "code": "OUT_TRADE_NO_USED"
}
```

---

## 前端调用示例

### JavaScript / TypeScript

```javascript
// JSAPI支付（微信内H5/小程序）
async function createJSAPIOrder(orderData) {
  const response = await fetch('/api/wechat/pay/jsapi', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      out_trade_no: orderData.orderNo,
      total_amount: orderData.amount,  // 单位：分
      description: orderData.description,
      openid: orderData.openid
    })
  });

  const result = await response.json();

  if (result.success) {
    // 调起微信支付
    WeixinJSBridge.invoke('getBrandWCPayRequest', result.pay_params, (res) => {
      if (res.err_msg === 'get_brand_wcpay_request:ok') {
        // 支付成功
        console.log('支付成功');
      }
    });
  }
}

// Native支付（扫码支付）
async function createNativeOrder(orderData) {
  const response = await fetch('/api/wechat/pay/native', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      out_trade_no: orderData.orderNo,
      total_amount: orderData.amount,
      description: orderData.description
    })
  });

  const result = await response.json();

  if (result.success) {
    // 使用 code_url 生成二维码
    generateQRCode(result.code_url);
  }
}

// H5支付（手机浏览器）
async function createH5Order(orderData) {
  const response = await fetch('/api/wechat/pay/h5', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      out_trade_no: orderData.orderNo,
      total_amount: orderData.amount,
      description: orderData.description,
      payer_client_ip: orderData.clientIp,
      h5_type: 'Wap'
    })
  });

  const result = await response.json();

  if (result.success) {
    // 跳转到微信支付页面
    const redirectUrl = encodeURIComponent('https://your-site.com/pay/result');
    window.location.href = `${result.h5_url}&redirect_url=${redirectUrl}`;
  }
}

// 查询订单状态
async function queryOrder(outTradeNo) {
  const response = await fetch(`/api/wechat/pay/order/${outTradeNo}`);
  return response.json();
}

// 轮询支付结果
async function pollPaymentResult(outTradeNo, maxAttempts = 60) {
  for (let i = 0; i < maxAttempts; i++) {
    const result = await queryOrder(outTradeNo);

    if (result.trade_state === 'SUCCESS') {
      return { success: true, data: result };
    } else if (result.trade_state === 'CLOSED' || result.trade_state === 'PAYERROR') {
      return { success: false, data: result };
    }

    // 等待2秒后再查询
    await new Promise(resolve => setTimeout(resolve, 2000));
  }

  return { success: false, message: '查询超时' };
}
```

### 微信小程序

```javascript
// 小程序支付
async function wxMiniProgramPay(orderData) {
  // 1. 调用后端创建订单
  const res = await wx.request({
    url: 'https://your-api.com/api/wechat/pay/jsapi',
    method: 'POST',
    data: {
      out_trade_no: orderData.orderNo,
      total_amount: orderData.amount,
      description: orderData.description,
      openid: orderData.openid
    }
  });

  if (res.data.success) {
    // 2. 调起微信支付
    const payParams = res.data.pay_params;

    wx.requestPayment({
      timeStamp: payParams.timeStamp,
      nonceStr: payParams.nonceStr,
      package: payParams.package,
      signType: payParams.signType,
      paySign: payParams.paySign,
      success(res) {
        console.log('支付成功', res);
      },
      fail(err) {
        console.log('支付失败', err);
      }
    });
  }
}
```

---

## 健康检查

```
GET /health
```

**响应**

```json
{
  "status": "healthy",
  "service": "wechat-pay-api"
}
```
