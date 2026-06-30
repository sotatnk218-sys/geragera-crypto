import streamlit as st
import hashlib
import secrets

# どんな日本語（漢字・カタカナ・濁点・英数字）でもバグらないように仕組みを変更
# 文字を1文字ずつUnicodeの数字(0-65535)に変換して処理します
MAX_CODE = 65536

def get_chaos_key(password, salt, length):
    hasher = hashlib.sha256((password + salt).encode())
    seed_int = int(hasher.hexdigest(), 16)
    x = 0.1 + (seed_int % 1000000) / 1250000.0
    
    key_codes = []
    for _ in range(length):
        x = 3.999 * x * (1.0 - x)
        # 0〜65535の範囲で乱数を生成
        code = int(x * 10000000) % MAX_CODE
        key_codes.append(code)
    return key_codes

def encrypt_chaos(text, password):
    # 毎回変わる3文字のソルト
    salt = "".join(secrets.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(3))
    key_codes = get_chaos_key(password, salt, len(text))
    
    cipher_body = []
    for i, char in enumerate(text):
        char_code = ord(char)  # 文字をUnicodeの数字に変換
        key_code = key_codes[i]
        encoded_val = (char_code + key_code) % MAX_CODE
        
        # 1文字の日本語を、3文字のアルファベット(a-z)に変換して完全にカモフラージュ
        c1 = chr(ord('a') + (encoded_val // (26 * 26)))
        c2 = chr(ord('a') + ((encoded_val // 26) % 26))
        c3 = chr(ord('a') + (encoded_val % 26))
        cipher_body.append(c1 + c2 + c3)
        
    return salt + "".join(cipher_body)

def decrypt_chaos(cipher_text, password):
    if len(cipher_text) < 3:
        return "エラー: 暗号文が短すぎます。"
    
    salt = cipher_text[:3]
    body = cipher_text[3:]
    
    # 3文字で1文字分
    message_length = len(body) // 3
    key_codes = get_chaos_key(password, salt, message_length)
    
    decrypted_text = []
    for i in range(message_length):
        triplet = body[i*3 : i*3+3]
        if len(triplet) < 3:
            break
            
        key_code = key_codes[i]
        
        # 3文字のアルファベットから数値を復元
        v1 = ord(triplet[0]) - ord('a')
        v2 = ord(triplet[1]) - ord('a')
        v3 = ord(triplet[2]) - ord('a')
        encoded_val = v1 * (26 * 26) + v2 * 26 + v3
        
        # 鍵を引いて元の文字コードに戻す
        char_code = (encoded_val - key_code) % MAX_CODE
        decrypted_text.append(chr(char_code))
        
    return "".join(decrypted_text)

# === 🌐 StreamlitによるWeb画面のデザイン ===
st.set_page_config(page_title="マジで絶対解けない暗号", page_icon="🔐")
st.title("マジで絶対解けない暗号")

tab1, tab2 = st.tabs([" 暗号化（つくる）", " 解読（読む）"])

with tab1:
    st.header("日本語を暗号化する")
    input_text = st.text_input("暗号化したいメッセージ（漢字やカタカナもOK）")
    
    # 🔥 最初は空っぽ。ここに自分で「start0218」と打ち込みます
    enc_password = st.text_input("共通パスワード", type="password", key="enc_pw", placeholder="パスワードを入力してください")
    
    if st.button("暗号文を生成"):
        if input_text and enc_password:
            cipher_result = encrypt_chaos(input_text, enc_password)
            st.success("暗号化が完了しました！以下の文字列を相手に送ってください。")
            st.code(cipher_result, language=None)
        else:
            st.warning("メッセージとパスワードを入力してください。")

with tab2:
    st.header("暗号文を解読する")
    input_cipher = st.text_area("解読したい暗号文（アルファベットの羅列）")
    
    # 🔥 解読側も空っぽ。同じく「start0218」と打ち込みます
    dec_password = st.text_input("共通パスワード", type="password", key="dec_pw", placeholder="パスワードを入力してください")
    
    if st.button("自動解読する"):
        if input_cipher and dec_password:
            decrypted_result = decrypt_chaos(input_cipher.strip(), dec_password)
            st.info("解読結果:")
            st.subheader(decrypted_result)
        else:
            st.warning("暗号文とパスワードを入力してください。")