-- =====================================================
-- 支付系统数据库初始化脚本
-- 数据库: refly
-- Schema: ry_vue
-- 容器: refly_db (端口: 35432)
-- =====================================================

-- 创建 Schema (如果不存在)
CREATE SCHEMA IF NOT EXISTS ry_vue;

-- 设置搜索路径
SET search_path TO ry_vue;

-- =====================================================
-- 1. 支付订单表 (pay_order)
-- =====================================================
CREATE TABLE IF NOT EXISTS ry_vue.pay_order (
    id              SERIAL PRIMARY KEY,
    out_trade_no    VARCHAR(64) NOT NULL UNIQUE,
    transaction_id  VARCHAR(64),
    pay_channel     VARCHAR(20) NOT NULL,
    pay_type        VARCHAR(20) NOT NULL,
    amount          INTEGER NOT NULL,
    payer_amount    INTEGER,
    currency        VARCHAR(10) NOT NULL DEFAULT 'CNY',
    description     VARCHAR(256) NOT NULL,
    attach          VARCHAR(512),
    payer_id        VARCHAR(128),
    status          VARCHAR(20) NOT NULL DEFAULT 'pending',
    success_time    TIMESTAMP,
    close_time      TIMESTAMP,
    expire_time     TIMESTAMP,
    notify_url      VARCHAR(512),
    raw_response    TEXT,
    remark          VARCHAR(512),
    create_time     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    update_time     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE ry_vue.pay_order IS '支付订单表';
COMMENT ON COLUMN ry_vue.pay_order.id IS '订单ID';
COMMENT ON COLUMN ry_vue.pay_order.out_trade_no IS '商户订单号';
COMMENT ON COLUMN ry_vue.pay_order.transaction_id IS '支付渠道订单号';
COMMENT ON COLUMN ry_vue.pay_order.pay_channel IS '支付渠道(wechat/alipay)';
COMMENT ON COLUMN ry_vue.pay_order.pay_type IS '支付方式(jsapi/native/h5/app/page/wap)';
COMMENT ON COLUMN ry_vue.pay_order.amount IS '订单金额(分)';
COMMENT ON COLUMN ry_vue.pay_order.payer_amount IS '实际支付金额(分)';
COMMENT ON COLUMN ry_vue.pay_order.currency IS '货币类型';
COMMENT ON COLUMN ry_vue.pay_order.description IS '订单描述';
COMMENT ON COLUMN ry_vue.pay_order.attach IS '附加数据';
COMMENT ON COLUMN ry_vue.pay_order.payer_id IS '用户标识(openid/buyer_id)';
COMMENT ON COLUMN ry_vue.pay_order.status IS '订单状态(pending/success/closed/refunding/refunded/failed)';
COMMENT ON COLUMN ry_vue.pay_order.success_time IS '支付成功时间';
COMMENT ON COLUMN ry_vue.pay_order.close_time IS '订单关闭时间';
COMMENT ON COLUMN ry_vue.pay_order.expire_time IS '过期时间';
COMMENT ON COLUMN ry_vue.pay_order.notify_url IS '回调通知URL';
COMMENT ON COLUMN ry_vue.pay_order.raw_response IS '原始响应数据';
COMMENT ON COLUMN ry_vue.pay_order.remark IS '备注';
COMMENT ON COLUMN ry_vue.pay_order.create_time IS '创建时间';
COMMENT ON COLUMN ry_vue.pay_order.update_time IS '更新时间';

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_pay_order_out_trade_no ON ry_vue.pay_order(out_trade_no);
CREATE INDEX IF NOT EXISTS idx_pay_order_transaction_id ON ry_vue.pay_order(transaction_id);
CREATE INDEX IF NOT EXISTS idx_pay_order_status ON ry_vue.pay_order(status);
CREATE INDEX IF NOT EXISTS idx_pay_order_channel_status ON ry_vue.pay_order(pay_channel, status);
CREATE INDEX IF NOT EXISTS idx_pay_order_create_time ON ry_vue.pay_order(create_time);

-- =====================================================
-- 2. 退款记录表 (pay_refund)
-- =====================================================
CREATE TABLE IF NOT EXISTS ry_vue.pay_refund (
    id                      SERIAL PRIMARY KEY,
    order_id                INTEGER NOT NULL,
    out_trade_no            VARCHAR(64) NOT NULL,
    out_refund_no           VARCHAR(64) NOT NULL UNIQUE,
    refund_id               VARCHAR(64),
    pay_channel             VARCHAR(20) NOT NULL,
    total_amount            INTEGER NOT NULL,
    refund_amount           INTEGER NOT NULL,
    reason                  VARCHAR(256),
    status                  VARCHAR(20) NOT NULL DEFAULT 'pending',
    success_time            TIMESTAMP,
    user_received_account   VARCHAR(128),
    raw_response            TEXT,
    remark                  VARCHAR(512),
    create_time             TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    update_time             TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE ry_vue.pay_refund IS '退款记录表';
COMMENT ON COLUMN ry_vue.pay_refund.id IS '退款ID';
COMMENT ON COLUMN ry_vue.pay_refund.order_id IS '关联订单ID';
COMMENT ON COLUMN ry_vue.pay_refund.out_trade_no IS '商户订单号';
COMMENT ON COLUMN ry_vue.pay_refund.out_refund_no IS '商户退款单号';
COMMENT ON COLUMN ry_vue.pay_refund.refund_id IS '支付渠道退款单号';
COMMENT ON COLUMN ry_vue.pay_refund.pay_channel IS '支付渠道(wechat/alipay)';
COMMENT ON COLUMN ry_vue.pay_refund.total_amount IS '原订单金额(分)';
COMMENT ON COLUMN ry_vue.pay_refund.refund_amount IS '退款金额(分)';
COMMENT ON COLUMN ry_vue.pay_refund.reason IS '退款原因';
COMMENT ON COLUMN ry_vue.pay_refund.status IS '退款状态(pending/success/closed/processing/abnormal)';
COMMENT ON COLUMN ry_vue.pay_refund.success_time IS '退款成功时间';
COMMENT ON COLUMN ry_vue.pay_refund.user_received_account IS '退款入账账户';
COMMENT ON COLUMN ry_vue.pay_refund.raw_response IS '原始响应数据';
COMMENT ON COLUMN ry_vue.pay_refund.remark IS '备注';
COMMENT ON COLUMN ry_vue.pay_refund.create_time IS '创建时间';
COMMENT ON COLUMN ry_vue.pay_refund.update_time IS '更新时间';

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_pay_refund_order_id ON ry_vue.pay_refund(order_id);
CREATE INDEX IF NOT EXISTS idx_pay_refund_out_trade_no ON ry_vue.pay_refund(out_trade_no);
CREATE INDEX IF NOT EXISTS idx_pay_refund_out_refund_no ON ry_vue.pay_refund(out_refund_no);
CREATE INDEX IF NOT EXISTS idx_pay_refund_refund_id ON ry_vue.pay_refund(refund_id);
CREATE INDEX IF NOT EXISTS idx_pay_refund_status ON ry_vue.pay_refund(status);
CREATE INDEX IF NOT EXISTS idx_pay_refund_channel_status ON ry_vue.pay_refund(pay_channel, status);
CREATE INDEX IF NOT EXISTS idx_pay_refund_create_time ON ry_vue.pay_refund(create_time);

-- =====================================================
-- 3. 支付通知日志表 (pay_notify_log)
-- =====================================================
CREATE TABLE IF NOT EXISTS ry_vue.pay_notify_log (
    id                  SERIAL PRIMARY KEY,
    notify_type         VARCHAR(20) NOT NULL,
    pay_channel         VARCHAR(20) NOT NULL,
    out_trade_no        VARCHAR(64),
    out_refund_no       VARCHAR(64),
    transaction_id      VARCHAR(64),
    event_type          VARCHAR(64),
    request_headers     TEXT,
    request_body        TEXT,
    decrypted_data      TEXT,
    process_status      VARCHAR(20) NOT NULL DEFAULT 'pending',
    process_message     VARCHAR(512),
    process_time        TIMESTAMP,
    client_ip           VARCHAR(64),
    create_time         TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    update_time         TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE ry_vue.pay_notify_log IS '支付通知日志表';
COMMENT ON COLUMN ry_vue.pay_notify_log.id IS '日志ID';
COMMENT ON COLUMN ry_vue.pay_notify_log.notify_type IS '通知类型(payment/refund)';
COMMENT ON COLUMN ry_vue.pay_notify_log.pay_channel IS '支付渠道(wechat/alipay)';
COMMENT ON COLUMN ry_vue.pay_notify_log.out_trade_no IS '商户订单号';
COMMENT ON COLUMN ry_vue.pay_notify_log.out_refund_no IS '商户退款单号';
COMMENT ON COLUMN ry_vue.pay_notify_log.transaction_id IS '支付渠道订单号';
COMMENT ON COLUMN ry_vue.pay_notify_log.event_type IS '通知事件类型';
COMMENT ON COLUMN ry_vue.pay_notify_log.request_headers IS '请求头';
COMMENT ON COLUMN ry_vue.pay_notify_log.request_body IS '请求体';
COMMENT ON COLUMN ry_vue.pay_notify_log.decrypted_data IS '解密后数据';
COMMENT ON COLUMN ry_vue.pay_notify_log.process_status IS '处理结果(pending/success/failed)';
COMMENT ON COLUMN ry_vue.pay_notify_log.process_message IS '处理消息';
COMMENT ON COLUMN ry_vue.pay_notify_log.process_time IS '处理时间';
COMMENT ON COLUMN ry_vue.pay_notify_log.client_ip IS '客户端IP';
COMMENT ON COLUMN ry_vue.pay_notify_log.create_time IS '创建时间';
COMMENT ON COLUMN ry_vue.pay_notify_log.update_time IS '更新时间';

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_pay_notify_log_notify_type ON ry_vue.pay_notify_log(notify_type);
CREATE INDEX IF NOT EXISTS idx_pay_notify_log_out_trade_no ON ry_vue.pay_notify_log(out_trade_no);
CREATE INDEX IF NOT EXISTS idx_pay_notify_log_out_refund_no ON ry_vue.pay_notify_log(out_refund_no);
CREATE INDEX IF NOT EXISTS idx_pay_notify_log_process_status ON ry_vue.pay_notify_log(process_status);
CREATE INDEX IF NOT EXISTS idx_pay_notify_log_type_channel ON ry_vue.pay_notify_log(notify_type, pay_channel);
CREATE INDEX IF NOT EXISTS idx_pay_notify_log_create_time ON ry_vue.pay_notify_log(create_time);

-- =====================================================
-- 完成
-- =====================================================
