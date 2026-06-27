from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
import uuid
import json
from typing import Dict, List
import uvicorn

app = FastAPI()

# Cơ sở dữ liệu giả lập các ngân hàng Việt Nam
BANKS = {
    "VCB": "Vietcombank",
    "CTG": "VietinBank",
    "BIDV": "BIDV",
    "AGB": "Agribank",
    "VPB": "VPBank",
    "TPB": "TPBank",
    "MBB": "MB Bank",
    "TECH": "Techcombank",
    "ACB": "ACB",
    "SAC": "Sacombank",
    "HDB": "HDBank",
    "SHB": "SHB",
    "OCB": "OCB",
    "MSB": "MSB",
    "NAB": "Nam A Bank",
    "ABB": "ABBank",
    "VIB": "VIB",
    "SEA": "SeABank",
    "EIB": "Eximbank",
    "STB": "Sacombank"
}

# Lưu trữ token tạm (thực tế dùng Redis hoặc DB)
tokens_db: Dict[str, Dict] = {}

class BankAccount(BaseModel):
    bank_code: str
    phone: str
    app_password: str
    account_number: str

@app.post("/api/register_bank", response_class=JSONResponse)
async def register_bank(account: BankAccount):
    # Kiểm tra bank_code có hợp lệ không
    if account.bank_code not in BANKS:
        raise HTTPException(status_code=400, detail="Mã ngân hàng không hợp lệ")
    
    # Tạo token API giả lập (cấu trúc base64 giả)
    token_payload = {
        "bank": account.bank_code,
        "phone": account.phone[-4:],  # chỉ lấy 4 số cuối vì bảo mật
        "account": account.account_number[-4:],
        "sid": str(uuid.uuid4()).replace("-", "")[:16]
    }
    api_token = "BANK_API_" + json.dumps(token_payload).encode('ascii').hex()
    
    # Lưu token
    tokens_db[api_token] = {
        "phone": account.phone,
        "account_number": account.account_number,
        "bank": BANKS[account.bank_code],
        "bank_code": account.bank_code
    }
    
    return {
        "success": True,
        "message": "Đăng ký thành công!",
        "token": api_token,
        "user_info": {
            "bank": BANKS[account.bank_code],
            "phone": account.phone,
            "account_number": account.account_number
        }
    }

@app.get("/api/banks", response_class=JSONResponse)
async def get_banks():
    return {"banks": BANKS}

# Giao diện HTML nhúng
@app.get("/", response_class=HTMLResponse)
async def index():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Bank API - Đăng ký</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 500px; margin: 50px auto; padding: 20px; background: #f4f4f9; }
            .container { background: white; padding: 25px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            label { display: block; margin: 12px 0 5px; font-weight: bold; }
            select, input { width: 100%; padding: 10px; margin-bottom: 10px; border: 1px solid #ccc; border-radius: 4px; }
            button { width: 100%; padding: 12px; background: #28a745; color: white; border: none; border-radius: 4px; font-size: 16px; cursor: pointer; }
            button:hover { background: #218838; }
            .modal { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); align-items: center; justify-content: center; }
            .modal-content { background: white; padding: 30px; border-radius: 10px; max-width: 450px; width: 90%; position: relative; }
            .modal-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #ddd; padding-bottom: 10px; }
            .close { cursor: pointer; font-size: 24px; }
            .token-box { background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 15px 0; word-break: break-all; font-family: monospace; border: 1px dashed #007bff; }
            .copy-btn { background: #007bff; color: white; border: none; padding: 8px 15px; border-radius: 4px; cursor: pointer; }
            .copy-btn:hover { background: #0056b3; }
            .info { background: #e9f7ef; padding: 10px; border-radius: 5px; margin: 10px 0; }
        </style>
    </head>
    <body>
    <div class="container">
        <h2>Đăng ký tài khoản Bank API</h2>
        <form id="bankForm">
            <label>Ngân hàng:</label>
            <select id="bankCode" required>
                <option value="">-- Chọn ngân hàng --</option>
                <option value="VCB">Vietcombank</option>
                <option value="CTG">VietinBank</option>
                <option value="BIDV">BIDV</option>
                <option value="AGB">Agribank</option>
                <option value="VPB">VPBank</option>
                <option value="TPB">TPBank</option>
                <option value="MBB">MB Bank</option>
                <option value="TECH">Techcombank</option>
                <option value="ACB">ACB</option>
                <option value="SAC">Sacombank</option>
                <option value="HDB">HDBank</option>
                <option value="SHB">SHB</option>
                <option value="OCB">OCB</option>
                <option value="MSB">MSB</option>
                <option value="NAB">Nam A Bank</option>
                <option value="ABB">ABBank</option>
                <option value="VIB">VIB</option>
                <option value="SEA">SeABank</option>
                <option value="EIB">Eximbank</option>
                <option value="STB">Sacombank</option>
            </select>

            <label>Số điện thoại đăng nhập:</label>
            <input type="text" id="phone" placeholder="Nhập số điện thoại" required>

            <label>Mật khẩu ứng dụng:</label>
            <input type="password" id="appPassword" placeholder="Nhập mật khẩu" required>

            <label>Số tài khoản:</label>
            <input type="text" id="accountNumber" placeholder="Nhập số tài khoản" required>

            <button type="submit">Thêm ngay</button>
        </form>
    </div>

    <!-- Modal -->
    <div id="successModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <h3>✅ Đăng ký thành công</h3>
                <span class="close" onclick="closeModal()">&times;</span>
            </div>
            <div class="info" id="userInfo"></div>
            <label>Token API thật:</label>
            <div class="token-box" id="tokenDisplay"></div>
            <button class="copy-btn" onclick="copyToken()">📋 Sao chép token</button>
        </div>
    </div>

    <script>
        const form = document.getElementById('bankForm');
        const modal = document.getElementById('successModal');
        const tokenDisplay = document.getElementById('tokenDisplay');
        const userInfo = document.getElementById('userInfo');

        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const bankCode = document.getElementById('bankCode').value;
            const phone = document.getElementById('phone').value;
            const appPassword = document.getElementById('appPassword').value;
            const accountNumber = document.getElementById('accountNumber').value;

            if (!bankCode || !phone || !appPassword || !accountNumber) {
                alert('Vui lòng điền đầy đủ thông tin');
                return;
            }

            try {
                const response = await fetch('/api/register_bank', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        bank_code: bankCode,
                        phone: phone,
                        app_password: appPassword,
                        account_number: accountNumber
                    })
                });

                const data = await response.json();
                if (data.success) {
                    // Hiển thị modal
                    userInfo.innerHTML = `
                        <strong>Ngân hàng:</strong> ${data.user_info.bank}<br>
                        <strong>SĐT:</strong> ${data.user_info.phone}<br>
                        <strong>Số tài khoản:</strong> ${data.user_info.account_number}
                    `;
                    tokenDisplay.textContent = data.token;
                    modal.style.display = 'flex';
                } else {
                    alert('Lỗi: ' + data.detail);
                }
            } catch (error) {
                alert('Lỗi kết nối: ' + error.message);
            }
        });

        function closeModal() {
            modal.style.display = 'none';
        }

        function copyToken() {
            const token = tokenDisplay.textContent;
            navigator.clipboard.writeText(token).then(() => {
                alert('Đã sao chép token!');
            }).catch(() => {
                // Fallback
                const range = document.createRange();
                range.selectNode(tokenDisplay);
                window.getSelection().removeAllRanges();
                window.getSelection().addRange(range);
                document.execCommand('copy');
                alert('Đã sao chép token!');
            });
        }

        // Đóng modal khi click bên ngoài
        window.onclick = function(event) {
            if (event.target === modal) {
                closeModal();
            }
        }
    </script>
    </body>
    </html>
    """
    return html

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
