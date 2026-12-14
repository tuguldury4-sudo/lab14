# Ажил 3 · Локатор сэргээх санал

- Туслах: Codex, GPT-6.2-sol
- Огноо: 2026-12-14

## Хүсэлт

> demo-v2.html-ийн DOM-д үндэслэн ажиллахгүй болсон `#loginBtn`-ийн оронд шинэ локатор санал болго. Итгэлцлийн үндэслэл болон шалгаж батлах зүйлийг тайлбарла.

```html
<form class="auth-form">
  <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
  <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
  <button class="btn btn-primary" type="submit">Нэвтрэх</button>
</form>
```

## AI-ийн санал

`form.auth-form button[type="submit"]` нь нэвтрэх маягтын submit товчийг ононо. Тухайн DOM-д нэг тохирох товч байгаа тул итгэл өндөр. Тестэд яг нэг элемент таарч, бичвэр нь «Нэвтрэх» болохыг шалгаад дар. Маягтын CSS class өөрчлөгдвөл дахин шалгах хэрэгтэй.
