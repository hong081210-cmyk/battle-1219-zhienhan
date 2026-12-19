import time
import requests
import streamlit as st

st.set_page_config(page_title="智恩涵 vs 尹子璐 战报", layout="wide")

# 把下面 <你的用户名> 和 <你的仓库名> 换成你自己的
DATA_URL = "https://raw.githubusercontent.com/<你的用户名>/<你的仓库名>/main/live_data.json"


def load_data() -> dict:
    # 拼时间戳参数防止 GitHub Raw 缓存
    resp = requests.get(f"{DATA_URL}?t={int(time.time())}", timeout=10)
    resp.raise_for_status()
    return resp.json()


def draw_board():
    try:
        data = load_data()
    except Exception as exc:
        st.error(f"读取战报数据失败：{exc}")
        return

    st.subheader(data.get("battle_status", "等待数据"))
    st.caption(f"{data.get('window_status', '')} ｜ 最后更新：{data.get('update_time', '-')}")

    shops = data.get("shops", {})
    col_a, col_b = st.columns(2)

    for col, key, icon in [(col_a, "shop_a", "🔵"), (col_b, "shop_b", "🩷")]:
        shop = shops.get(key, {})
        with col:
            st.markdown(f"### {icon} {shop.get('name', key)}")
            st.metric("总销售额", f"￥{float(shop.get('total_amount', 0.0)):.2f}")

            with st.expander("查看商品明细与库存记录"):
                st.caption(f"总销量：{shop.get('total_qty', 0)} 件")
                for it in shop.get("items", []):
                    st.write(
                        f"**{it.get('title')}**（ID: {it.get('item_id')}）— "
                        f"库存: {it.get('stock_display', '-')} | "
                        f"销量: {it.get('qty', 0)} | "
                        f"销售额: ￥{float(it.get('amount', 0.0)):.2f}"
                    )
                    for sku in it.get("skus", []):
                        st.caption(
                            f"↳ {sku.get('sku_title')}（￥{float(sku.get('price', 0)):.2f}）"
                            f"：库存 {sku.get('stock')} / 销量 {sku.get('qty')} / ￥{float(sku.get('amount', 0)):.2f}"
                        )

                st.markdown("**库存变化记录**")
                changes = shop.get("changes", [])
                if not changes:
                    st.caption("暂无库存变化记录")
                for ch in changes:
                    st.text(
                        f"[{ch.get('time')}] {ch.get('item')} - {ch.get('sku')}："
                        f"{ch.get('prev_stock')} → {ch.get('curr_stock')}（{ch.get('desc')}）"
                    )


if hasattr(st, "fragment"):
    @st.fragment(run_every=30)
    def auto_refresh():
        draw_board()
    auto_refresh()
else:
    draw_board()
