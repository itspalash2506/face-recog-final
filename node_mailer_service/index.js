const express = require('express');
const cors = require('cors');
const nodemailer = require('nodemailer');
const dotenv = require('dotenv');

dotenv.config();

const app = express();
app.use(cors());
app.use(express.json({ limit: '5mb' }));

const SMTP_HOST = process.env.SMTP_HOST || 'smtp.gmail.com';
const SMTP_PORT = parseInt(process.env.SMTP_PORT || '587', 10);
const SMTP_SECURE = (process.env.SMTP_SECURE || 'false') === 'true';
const SMTP_USER = 'palash.ghosh2022@vitstudent.ac.in';
const SMTP_PASS = 'uene nlpd xwhw dwxl'
const FROM_EMAIL = process.env.FROM_EMAIL || process.env.GMAIL_FROM_EMAIL || 'no-reply@example.com';
const FROM_NAME = process.env.FROM_NAME || 'Face Recognition';

let transporter;
try {
  transporter = nodemailer.createTransport({
    host: SMTP_HOST,
    port: SMTP_PORT,
    secure: SMTP_SECURE,
    auth: SMTP_USER && SMTP_PASS ? { user: SMTP_USER, pass: SMTP_PASS } : undefined,
  });
} catch (err) {
  console.error('Error creating transporter', err);
}

app.get('/', (req, res) => res.send('Node Mailer Service is running'));

// POST /send-email
// body: { to: string, subject: string, html?: string, text?: string }
app.post('/send-email', async (req, res) => {
  try {
    const { to, subject, html, text } = req.body;
    if (!to || !subject) return res.status(400).json({ error: 'to and subject are required' });

    const from = `${FROM_NAME} <${FROM_EMAIL}>`;

    const msg = {
      from,
      to,
      subject,
      text: text || undefined,
      html: html || undefined,
    };

    if (!transporter) {
      return res.status(500).json({ error: 'Email transporter not configured' });
    }

    const info = await transporter.sendMail(msg);
    return res.json({ success: true, id: info.messageId, info });
  } catch (err) {
    console.error('Error sending email', err);
    return res.status(500).json({ success: false, error: String(err) });
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`Node Mailer Service listening on ${PORT}`));
