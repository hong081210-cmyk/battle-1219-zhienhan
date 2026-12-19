import time
import requests
import streamlit as st

st.set_page_config(page_title="智恩涵 vs 尹子璐 戰報", layout="wide")

DATA_URL = "https://raw.githubusercontent.com/hong081210-cmyk/battle-1219-zhienhan/main/live_data.json"


def load_data() -> dict:
    resp = requests.get(f"{DATA_URL}?t={int(time.time())}", timeout=10)
    resp.raise_for_status()
    return resp.json()


def draw_board():
    try:
        data = load_data()
    except Exception as exc:
        st.error(f"讀取戰報資料失敗：{exc}")
        return

    st.subheader(data.get("battle_status", "等待資料"))
    st.caption(f"{data.get('window_status', '')} ｜ 最後更新：{data.get('update_time', '-')}")

    shops = data.get("shops", {})
    col_a, col_b = st.columns(2)

    for col, key, icon in [(col_a, "shop_a", "🔵"), (col_b, "shop_b", "🩷")]:
        shop = shops.get(key, {})
        with col:
            st.markdown(f"### {icon} {shop.get('name', key)}")
            st.metric("總銷售額", f"￥{float(shop.get('total_amount', 0.0)):.2f}")

            with st.expander("查看商品明細與庫存記錄"):
                st.caption(f"總銷量：{shop.get('total_qty', 0)} 件")
                for it in shop.get("items", []):
                    st.write(
                        f"**{it.get('title')}**（ID: {it.get('item_id')}）— "
                        f"庫存: {it.get('stock_display', it.get('stock', '-'))} | "
                        f"銷量: {it.get('qty', 0)} | "
                        f"銷售額: ￥{float(it.get('amount', 0.0)):.2f}"
                    )
                    for sku in it.get("skus", []):
                        st.caption(
                            f"↳ {sku.get('sku_title')}（￥{float(sku.get('price', 0)):.2f}）"
                            f"：庫存 {sku.get('stock')} / 銷量 {sku.get('qty')} / ￥{float(sku.get('amount', 0)):.2f}"
                        )

                st.markdown("**庫存變化記錄**")
                changes = shop.get("changes", [])
                if not changes:
                    st.caption("暫無庫存變化記錄")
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
