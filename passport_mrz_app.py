import streamlit as st

# === контрольная цифра ICAO ===
def mrz_check_digit(data: str) -> str:
    values = {**{str(i): i for i in range(10)},
              **{chr(i + 55): i for i in range(10, 36)},
              '<': 0}
    weights = [7, 3, 1]
    total = sum(values.get(ch, 0) * weights[i % 3] for i, ch in enumerate(data))
    return str(total % 10)

# === конвертация даты ДДММГГ -> ГГММДД ===
def convert_date(date: str) -> str:
    if len(date) == 6:
        d, m, y = date[0:2], date[2:4], date[4:6]
        return y + m + d
    return date

# === генерация MRZ кода паспорта TD3 ===
def generate_passport_mrz(lastname, firstname, passport_no, nationality, country, birth, expiry, sex):
    lastname = lastname.upper().replace(" ", "<")
    firstname = firstname.upper().replace(" ", "<")
    passport_no = passport_no.upper()
    nationality = nationality.upper()
    country = country.upper()
    sex = sex.upper()

    birth = convert_date(birth)
    expiry = convert_date(expiry)

    pass_cd = mrz_check_digit(passport_no)
    birth_cd = mrz_check_digit(birth)
    expiry_cd = mrz_check_digit(expiry)

    # строка 1
    line1 = f"P<{country}{lastname}<<{firstname}".ljust(44, "<")[:44]

    # строка 2
    optional_data = "<" * 14
    body = f"{passport_no}{pass_cd}{nationality}{birth}{birth_cd}{sex}{expiry}{expiry_cd}{optional_data}"
    final_cd = mrz_check_digit(body)
    line2 = (body + final_cd)[:44]

    return line1, line2, final_cd


# === веб-интерфейс Streamlit ===
st.set_page_config(page_title="MRZ Генератор – Паспорт TD3", layout="centered")

st.title("🛂 MRZ Генератор (Паспорт, формат TD3 — 2 строки по 44 символа)")
st.markdown("Учебное приложение для генерации MRZ по стандарту **ICAO DOC 9303**.")

lastname = st.text_input("Фамилия (латиницей)", value="MUSTER")
firstname = st.text_input("Имя (латиницей)", value="MAX")
passport_no = st.text_input("Номер паспорта", value="C01X00T47")
nationality = st.text_input("Национальность (3 буквы)", value="D<<")
country = st.text_input("Страна выдачи (3 буквы)", value="D<<")
birth = st.text_input("Дата рождения (ДДММГГ)", value="261293")
expiry = st.text_input("Срок действия (ДДММГГ)", value="120832")
sex = st.selectbox("Пол", ["M", "F", "<"])

if st.button("Сгенерировать MRZ"):
    try:
        line1, line2, check = generate_passport_mrz(lastname, firstname, passport_no, nationality, country, birth, expiry, sex)
        st.success("✅ MRZ успешно сгенерирован!")
        st.code(f"{line1}\n{line2}", language="text")
        st.text(f"Контрольная сумма MRZ: {check}")
        st.markdown("---")
        st.markdown(
            f"""
            <div style="border:1px solid #777;background:#e0e0e0;padding:20px;width:660px;border-radius:6px;">
                <div style="background:#fff;padding:10px;font-family:Courier;">
                    <pre style="font-weight:bold;margin:0;line-height:1.2em;">
{line1}
{line2}
                    </pre>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    except Exception as e:
        st.error(f"Ошибка: {e}")
