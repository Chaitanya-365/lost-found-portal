# Lost and Found Portal

A modern, innovative web application for helping people find their lost belongings through smart matching technology.

## 🚀 Features

- **User Authentication**: Secure registration and login system
- **Smart Matching**: Intelligent algorithm to match lost and found items
- **Advanced Search**: Filter by category, status, location, and keywords
- **Item Management**: Add, view, and claim items with image support
- **Modern UI**: Beautiful, responsive design with animations
- **Real-time Updates**: Dynamic status changes from lost to claimed

## 🛠️ Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite (production-ready)
- **Frontend**: Bootstrap 5, AOS Animations
- **Deployment**: Ready for Heroku, Vercel, or any cloud platform

## 📦 Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd LostAndFoundPortal
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   ```
   http://127.0.0.1:5000
   ```

## 🌐 Deployment Options

### Option 1: Heroku (Recommended)

1. **Install Heroku CLI**
   ```bash
   npm install -g heroku
   ```

2. **Login to Heroku**
   ```bash
   heroku login
   ```

3. **Create Heroku app**
   ```bash
   heroku create your-app-name
   ```

4. **Deploy to Heroku**
   ```bash
   git add .
   git commit -m "Initial deployment"
   git push heroku main
   ```

5. **Set environment variables**
   ```bash
   heroku config:set SECRET_KEY=your-secure-secret-key
   heroku config:set FLASK_ENV=production
   ```

### Option 2: Vercel

1. **Install Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **Deploy to Vercel**
   ```bash
   vercel --prod
   ```

3. **Set environment variables in Vercel dashboard**

### Option 3: PythonAnywhere

1. **Create a PythonAnywhere account**
2. **Upload your files**
3. **Install requirements**
4. **Configure web app**
5. **Set environment variables**

### Option 4: Self-hosted (VPS/Dedicated Server)

1. **Install required software**
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip nginx
   ```

2. **Clone and setup**
   ```bash
   git clone <your-repo-url>
   cd LostAndFoundPortal
   pip3 install -r requirements.txt
   ```

3. **Setup Gunicorn service**
   ```bash
   sudo nano /etc/systemd/system/lostfound.service
   ```

4. **Configure Nginx**
   ```bash
   sudo nano /etc/nginx/sites-available/lostfound
   ```

## 🔧 Configuration

### Environment Variables

Create a `.env` file:

```env
SECRET_KEY=your-very-secure-secret-key
DATABASE_URL=sqlite:///lost_found_portal.db
UPLOAD_FOLDER=static/uploads
FLASK_ENV=production
FLASK_DEBUG=False
```

### Security Considerations

1. **Change the secret key** in production
2. **Use HTTPS** for secure connections
3. **Regular backups** of the database
4. **Monitor for suspicious activity**
5. **Keep dependencies updated**

## 📁 Project Structure

```
LostAndFoundPortal/
├── app.py                 # Main Flask application
├── wsgi.py               # WSGI entry point
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables
├── Procfile             # Heroku process definition
├── runtime.txt          # Python version specification
├── static/              # Static files (CSS, JS, images)
│   └── uploads/         # User uploaded images
├── templates/           # HTML templates
├── lost_found_portal.db # SQLite database
└── README.md           # This file
```

## 🎨 Customization

### Changing Colors

Edit the CSS variables in `templates/base.html`:

```css
:root {
    --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    --secondary-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    /* Add more colors */
}
```

### Adding Categories

Update the category options in `templates/add_item.html`:

```html
<option value="NewCategory">New Category</option>
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🆘 Support

For issues and questions:
- Create an issue on GitHub
- Email: support@lostfoundportal.com
- Check the documentation

## 🔄 Updates

Regular updates include:
- Security patches
- New features
- Performance improvements
- Bug fixes

---

**Made with ❤️ for communities worldwide**
