# test_api.py

import requests
import json

BASE_URL = "http://localhost:8000"

token = None


def print_section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def print_success(message):
    print(f"[OK] {message}")


def print_error(message):
    print(f"[ERROR] {message}")


# =========================================================
# STATUS
# =========================================================

def test_status():

    print_section("TESTANDO /status")

    try:

        response = requests.get(
            f"{BASE_URL}/status"
        )

        print("Status Code:", response.status_code)
        print("Response:", response.json())

        if response.status_code == 200:
            print_success("/status funcionando")
        else:
            print_error("/status falhou")

    except Exception as e:
        print_error(str(e))


# =========================================================
# LOGIN
# =========================================================

def test_login():

    global token

    print_section("TESTANDO /auth/login")

    body = {
        "email": "usuario@empresa.com",
        "password": "senha123"
    }

    try:

        response = requests.post(
            f"{BASE_URL}/auth/login",
            json=body
        )

        print("Status Code:", response.status_code)
        print("Response:", response.json())

        if response.status_code == 200:

            token = response.json()["token"]

            print_success("Login funcionando")
            print_success(f"Token recebido")

        else:
            print_error("Login falhou")

    except Exception as e:
        print_error(str(e))


# =========================================================
# REFRESH
# =========================================================

def test_refresh():

    print_section("TESTANDO /auth/refresh")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.post(
            f"{BASE_URL}/auth/refresh",
            headers=headers
        )

        print("Status Code:", response.status_code)
        print("Response:", response.json())

        if response.status_code == 200:
            print_success("Refresh funcionando")
        else:
            print_error("Refresh falhou")

    except Exception as e:
        print_error(str(e))


# =========================================================
# DOCUMENTS
# =========================================================

def test_documents():

    print_section("TESTANDO /documents")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.get(
            f"{BASE_URL}/documents",
            headers=headers
        )

        print("Status Code:", response.status_code)

        data = response.json()

        print(
            json.dumps(
                data,
                indent=2,
                ensure_ascii=False
            )
        )

        if response.status_code == 200:
            print_success("/documents funcionando")
        else:
            print_error("/documents falhou")

    except Exception as e:
        print_error(str(e))


# =========================================================
# DOCUMENT DETAILS
# =========================================================

def test_document_details():

    print_section("TESTANDO /documents/{id}")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.get(
            f"{BASE_URL}/documents/1",
            headers=headers
        )

        print("Status Code:", response.status_code)

        print(
            json.dumps(
                response.json(),
                indent=2,
                ensure_ascii=False
            )
        )

        if response.status_code == 200:
            print_success("Detalhes documento funcionando")
        else:
            print_error("Detalhes documento falhou")

    except Exception as e:
        print_error(str(e))


# =========================================================
# DOWNLOAD FILE
# =========================================================

def test_download():

    print_section("TESTANDO DOWNLOAD")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.get(
            f"{BASE_URL}/documents/1/file",
            headers=headers
        )

        print("Status Code:", response.status_code)

        if response.status_code == 200:

            with open("download_test.pdf", "wb") as f:
                f.write(response.content)

            print_success("Download funcionando")
            print_success("Arquivo salvo: download_test.pdf")

        else:
            print_error("Download falhou")

    except Exception as e:
        print_error(str(e))


# =========================================================
# UPLOAD
# =========================================================

def test_upload():

    print_section("TESTANDO /upload")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # cria arquivo fake

    test_file_name = "upload_test.pdf"

    with open(test_file_name, "wb") as f:
        f.write(b"TEST PDF FILE")

    files = {
        "file": (
            test_file_name,
            open(test_file_name, "rb"),
            "application/pdf"
        )
    }

    data = {
        "title": "Arquivo Teste",
        "category": "Testes"
    }

    try:

        response = requests.post(
            f"{BASE_URL}/upload",
            headers=headers,
            files=files,
            data=data
        )

        print("Status Code:", response.status_code)

        print(
            json.dumps(
                response.json(),
                indent=2,
                ensure_ascii=False
            )
        )

        if response.status_code == 200:
            print_success("Upload funcionando")
        else:
            print_error("Upload falhou")

    except Exception as e:
        print_error(str(e))


# =========================================================
# FAVORITES
# =========================================================

favorite_id = None


def test_add_favorite():

    global favorite_id

    print_section("TESTANDO /favorites")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    body = {
        "document_id": 1
    }

    try:

        response = requests.post(
            f"{BASE_URL}/favorites",
            headers=headers,
            json=body
        )

        print("Status Code:", response.status_code)

        print(
            json.dumps(
                response.json(),
                indent=2,
                ensure_ascii=False
            )
        )

        if response.status_code == 200:

            favorite_id = response.json()["favorite_id"]

            print_success("Adicionar favorito funcionando")

        else:
            print_error("Adicionar favorito falhou")

    except Exception as e:
        print_error(str(e))


# =========================================================
# REMOVE FAVORITE
# =========================================================

def test_remove_favorite():

    if not favorite_id:
        print_error("Nenhum favorite_id disponível")
        return

    print_section("TESTANDO DELETE /favorites/{id}")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.delete(
            f"{BASE_URL}/favorites/{favorite_id}",
            headers=headers
        )

        print("Status Code:", response.status_code)

        print(
            json.dumps(
                response.json(),
                indent=2,
                ensure_ascii=False
            )
        )

        if response.status_code == 200:
            print_success("Remover favorito funcionando")
        else:
            print_error("Remover favorito falhou")

    except Exception as e:
        print_error(str(e))


# =========================================================
# DOWNLOADS
# =========================================================

def test_downloads():

    print_section("TESTANDO /downloads")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.get(
            f"{BASE_URL}/downloads",
            headers=headers
        )

        print("Status Code:", response.status_code)

        print(
            json.dumps(
                response.json(),
                indent=2,
                ensure_ascii=False
            )
        )

        if response.status_code == 200:
            print_success("/downloads funcionando")
        else:
            print_error("/downloads falhou")

    except Exception as e:
        print_error(str(e))


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    print("\n")
    print("=" * 60)
    print("SECUREVAULT API TEST")
    print("=" * 60)

    test_status()

    test_login()

    if token:

        test_refresh()

        test_documents()

        test_document_details()

        test_download()

        test_upload()

        test_add_favorite()

        test_remove_favorite()

        test_downloads()

    print("\n")
    print("=" * 60)
    print("TESTES FINALIZADOS")
    print("=" * 60)