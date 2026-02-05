import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

class EmailService:
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")

    def send_wellness_report(self, to_email: str, streak_data: dict, daily_log: dict):
        if not self.smtp_user or not self.smtp_password:
            print("Warning: SMTP credentials not set. Skipping email.")
            return False

        subject = f"Your Aura Wellness Update - {daily_log.get('date')}"
        
        # Create HTML Body
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #eee; border-radius: 10px;">
                    <h2 style="color: #D4A373;">Namaste! 🙏</h2>
                    <p>Here is your daily wellness summary for {daily_log.get('date')}:</p>
                    
                    <div style="background-color: #f9f9f9; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
                        <h3 style="margin-top: 0;">Daily Stats</h3>
                        <ul style="list-style: none; padding-left: 0;">
                            <li><strong>💧 Water:</strong> {daily_log.get('water')} glasses</li>
                            <li><strong>💤 Sleep:</strong> {daily_log.get('sleep')} hours</li>
                            <li><strong>🏋️ Exercise:</strong> {"✅ Done" if daily_log.get('exercise') else "❌ Missed"}</li>
                            <li><strong>🧘 Meditation:</strong> {"✅ Done" if daily_log.get('meditation') else "❌ Missed"}</li>
                            <li><strong>🥗 Diet:</strong> {"✅ Followed" if daily_log.get('dietFollowed') else "❌ Missed"}</li>
                        </ul>
                    </div>

                    <h3>Current Streaks 🔥</h3>
                    <p>Exercise: {streak_data.get('exercise')} days</p>
                    <p>Meditation: {streak_data.get('meditation')} days</p>
                    <p>Diet: {streak_data.get('diet')} days</p>

                    <p style="margin-top: 30px; font-size: 12px; color: #888;">
                        Keep up the great work on your journey to holistic health!
                        <br>
                        - Aura Vitality Guide
                    </p>
                </div>
            </body>
        </html>
        """

        msg = MIMEMultipart()
        msg['From'] = self.smtp_user
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(html, 'html'))

        try:
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            print(f"Successfully sent email to {to_email}")
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False

    def send_welcome_email(self, to_email: str, user_name: str = "Friend"):
        """
        Send a welcome email to newly registered users
        """
        if not self.smtp_user or not self.smtp_password:
            print("Warning: SMTP credentials not set. Skipping welcome email.")
            return False

        subject = "Welcome to Dhanvantari - Your Journey to Holistic Health Begins! 🌿"
        
        # Create HTML Body
        html = f"""
        <html>
            <body style="font-family: 'Arial', sans-serif; color: #333; background-color: #f4f4f4; margin: 0; padding: 20px;">
                <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 10px rgba(0,0,0,0.05); padding: 40px;">
                    
                    <h1 style="color: #2e7d32; margin-bottom: 10px; font-size: 24px; text-align: center;">Welcome to Dhanvantri AI</h1>

                    <p style="font-size: 16px; color: #333; margin-top: 20px;">
                      Hi <strong>{user_name}</strong>,
                    </p>

                    <p style="font-size: 15px; color: #555; line-height: 1.6;">
                      Thank you for joining <strong>Dhanvantri AI</strong> — your smart AI health assistant designed to help you track symptoms and receive meaningful health guidance every day.
                    </p>

                    <ul style="color: #444; line-height: 1.8; font-size: 15px; background-color: #f9f9f9; padding: 20px 40px; border-radius: 8px;">
                      <li>Ask health and symptom-related questions</li>
                      <li>Track daily health updates</li>
                      <li>Receive personalized AI guidance</li>
                    </ul>

                    <div style="text-align: center; margin: 35px 0;">
                      <a href="http://localhost:3000"
                         style="background: #2e7d32; color: white; padding: 14px 28px;
                                text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 16px;">
                        Open Dhanvantri AI
                      </a>
                    </div>

                    <p style="font-size: 14px; color: #777; text-align: center;">
                      Stay consistent with tracking — small updates daily lead to better health awareness.
                    </p>

                    <hr style="border: none; border-top: 1px solid #eee; margin: 25px 0;">

                    <p style="font-size: 13px; color: #999; text-align: center; line-height: 1.5;">
                      Team Dhanvantri AI<br>
                      Your AI Health Companion
                    </p>
                </div>
            </body>
        </html>
        """

        msg = MIMEMultipart()
        msg['From'] = self.smtp_user
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(html, 'html'))

        try:
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            print(f"✅ Successfully sent welcome email to {to_email}")
            return True
        except Exception as e:
            print(f"❌ Failed to send welcome email: {e}")
            return False

    def send_login_notification(self, to_email: str, user_name: str = "User", login_time: str = None, ip_address: str = "Unknown"):
        """
        Send a login notification email for security
        """
        if not self.smtp_user or not self.smtp_password:
            print("Warning: SMTP credentials not set. Skipping login notification.")
            return False

        from datetime import datetime
        if not login_time:
            login_time = datetime.now().strftime("%B %d, %Y at %I:%M %p")

        subject = "🔐 New Login to Your Dhanvantari Account"
        
        # Create HTML Body
        html = f"""
        <html>
            <body style="font-family: 'Arial', sans-serif; color: #333; background-color: #f4f4f4; margin: 0; padding: 20px;">
                <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 10px rgba(0,0,0,0.05); padding: 40px;">
                    
                    <h1 style="color: #1565c0; margin-bottom: 10px; font-size: 24px; text-align: center;">Security Alert: New Login</h1>

                    <p style="font-size: 16px; color: #333; margin-top: 20px;">
                      Hi <strong>{user_name}</strong>,
                    </p>

                    <p style="font-size: 15px; color: #555; line-height: 1.6;">
                      We detected a new login to your <strong>Dhanvantri AI</strong> account. If this was you, you can safely ignore this email.
                    </p>

                    <div style="background-color: #f9f9f9; padding: 15px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #1565c0;">
                        <p style="margin: 0; color: #333; font-size: 14px;"><strong>Time:</strong> {login_time}</p>
                        <p style="margin: 5px 0 0 0; color: #333; font-size: 14px;"><strong>IP Address:</strong> {ip_address}</p>
                        <p style="margin: 5px 0 0 0; color: #333; font-size: 14px;"><strong>Device:</strong> Web Browser</p>
                    </div>

                    <div style="background-color: #fff3e0; padding: 15px; border-radius: 8px; margin: 20px 0; border: 1px solid #ffb74d;">
                        <p style="margin: 0; color: #e65100; font-weight: bold;">⚠️ Wasn't You?</p>
                        <p style="margin: 5px 0 0 0; color: #555; font-size: 14px;">If you didn't log in at this time, please change your password immediately.</p>
                    </div>

                    <div style="text-align: center; margin: 35px 0;">
                      <a href="http://localhost:3000"
                         style="background: #1565c0; color: white; padding: 14px 28px;
                                text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 16px;">
                        Manage Account Settings
                      </a>
                    </div>

                    <hr style="border: none; border-top: 1px solid #eee; margin: 25px 0;">

                    <p style="font-size: 13px; color: #999; text-align: center; line-height: 1.5;">
                      Team Dhanvantri AI<br>
                      Security & Privacy Team
                    </p>
                </div>
            </body>
        </html>
        """

        msg = MIMEMultipart()
        msg['From'] = self.smtp_user
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(html, 'html'))

        try:
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            print(f"✅ Successfully sent login notification to {to_email}")
            return True
        except Exception as e:
            print(f"❌ Failed to send login notification: {e}")
            return False

    def send_weekly_summary(self, to_email: str, user_name: str, summary_data: dict):
        """
        Send weekly health summary email to users
        """
        if not self.smtp_user or not self.smtp_password:
            print("Warning: SMTP credentials not set. Skipping weekly summary.")
            return False

        from datetime import datetime
        week_ending = datetime.now().strftime("%B %d, %Y")

        subject = f"📊 Your Weekly Health Summary - {week_ending}"
        
        # Extract summary data
        diet_entries = summary_data.get('diet', {}).get('entries_this_week', 0)
        total_calories = summary_data.get('diet', {}).get('total_calories', 0)
        exercise_sessions = summary_data.get('exercise', {}).get('sessions_this_week', 0)
        exercise_minutes = summary_data.get('exercise', {}).get('total_minutes', 0)
        water_avg = summary_data.get('water', {}).get('average_glasses', 0)
        sleep_avg = summary_data.get('sleep', {}).get('average_hours', 0)
        
        html = f"""
        <html>
            <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; background-color: #f5f5f5; margin: 0; padding: 0;">
                <div style="max-width: 600px; margin: 30px auto; background-color: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <!-- Header -->
                    <div style="background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%); padding: 30px 20px; text-align: center;">
                        <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 700;">📊 Weekly Health Summary</h1>
                        <p style="color: #f0f0f0; margin: 10px 0 0 0; font-size: 14px;">Week Ending: {week_ending}</p>
                    </div>
                    
                    <!-- Main Content -->
                    <div style="padding: 40px 30px;">
                        <h2 style="color: #2E7D32; margin-top: 0; font-size: 22px;">Hi {user_name}! 🙏</h2>
                        
                        <p style="font-size: 16px; line-height: 1.6; color: #555;">
                            Here's your weekly health progress summary. Keep up the great work on your wellness journey!
                        </p>
                        
                        <!-- Stats Grid -->
                        <div style="margin: 30px 0;">
                            <!-- Diet Stats -->
                            <div style="background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%); padding: 20px; margin-bottom: 15px; border-radius: 12px; border-left: 4px solid #4CAF50;">
                                <h3 style="color: #2E7D32; margin: 0 0 10px 0; font-size: 18px;">🍃 Diet Tracking</h3>
                                <p style="margin: 5px 0; color: #555; font-size: 15px;">
                                    <strong>{diet_entries}</strong> meals logged | <strong>{total_calories:,}</strong> total calories
                                </p>
                            </div>
                            
                            <!-- Exercise Stats -->
                            <div style="background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%); padding: 20px; margin-bottom: 15px; border-radius: 12px; border-left: 4px solid #2196F3;">
                                <h3 style="color: #1565C0; margin: 0 0 10px 0; font-size: 18px;">💪 Exercise</h3>
                                <p style="margin: 5px 0; color: #555; font-size: 15px;">
                                    <strong>{exercise_sessions}</strong> sessions | <strong>{exercise_minutes}</strong> minutes total
                                </p>
                            </div>
                            
                            <!-- Water Stats -->
                            <div style="background: linear-gradient(135deg, #e0f7fa 0%, #b2ebf2 100%); padding: 20px; margin-bottom: 15px; border-radius: 12px; border-left: 4px solid #00BCD4;">
                                <h3 style="color: #00838F; margin: 0 0 10px 0; font-size: 18px;">💧 Hydration</h3>
                                <p style="margin: 5px 0; color: #555; font-size: 15px;">
                                    Average: <strong>{water_avg:.1f}</strong> glasses per day
                                </p>
                            </div>
                            
                            <!-- Sleep Stats -->
                            <div style="background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%); padding: 20px; margin-bottom: 15px; border-radius: 12px; border-left: 4px solid #9C27B0;">
                                <h3 style="color: #6A1B9A; margin: 0 0 10px 0; font-size: 18px;">😴 Sleep</h3>
                                <p style="margin: 5px 0; color: #555; font-size: 15px;">
                                    Average: <strong>{sleep_avg:.1f}</strong> hours per night
                                </p>
                            </div>
                        </div>
                        
                        <!-- Motivational Message -->
                        <div style="background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%); padding: 20px; margin: 25px 0; border-radius: 8px; border: 1px solid #ffb74d;">
                            <h3 style="color: #e65100; margin-top: 0; font-size: 16px;">✨ Keep Going!</h3>
                            <p style="margin: 10px 0 0 0; color: #555; font-size: 14px;">
                                "The secret of health for both mind and body is not to mourn for the past, worry about the future, or anticipate troubles, but to live in the present moment wisely and earnestly." - Buddha
                            </p>
                        </div>
                        
                        <!-- CTA Button -->
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="http://localhost:5173/app/tracker" style="display: inline-block; background-color: #4CAF50; color: #ffffff; padding: 14px 32px; text-decoration: none; border-radius: 8px; font-size: 16px; font-weight: 600; box-shadow: 0 2px 4px rgba(0,0,0,0.2);">
                                View Full Dashboard →
                            </a>
                        </div>
                        
                        <p style="font-size: 14px; line-height: 1.6; color: #666; margin-top: 30px;">
                            Stay consistent with your health goals. Small steps lead to big changes! 🌿
                        </p>
                    </div>
                    
                    <!-- Footer -->
                    <div style="background-color: #f5f5f5; padding: 25px 30px; text-align: center; border-top: 1px solid #e0e0e0;">
                        <p style="margin: 0; font-size: 13px; color: #888;">
                            This email was sent to <strong>{to_email}</strong>
                        </p>
                        <p style="margin: 10px 0 0 0; font-size: 12px; color: #999;">
                            © 2026 Dhanvantari - Holistic Health & Wellness Platform
                        </p>
                    </div>
                </div>
            </body>
        </html>
        """

        msg = MIMEMultipart()
        msg['From'] = self.smtp_user
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(html, 'html'))

        try:
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            print(f"✅ Successfully sent weekly summary to {to_email}")
            return True
        except Exception as e:
            print(f"❌ Failed to send weekly summary: {e}")
            return False

    def send_goal_achievement(self, to_email: str, user_name: str, goal_name: str, achievement_details: str):
        """
        Send congratulations email when user achieves a goal
        """
        if not self.smtp_user or not self.smtp_password:
            print("Warning: SMTP credentials not set. Skipping goal achievement email.")
            return False

        subject = f"🎉 Congratulations! You Achieved: {goal_name}"
        
        html = f"""
        <html>
            <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; background-color: #f5f5f5; margin: 0; padding: 0;">
                <div style="max-width: 600px; margin: 30px auto; background-color: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <!-- Header -->
                    <div style="background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%); padding: 40px 20px; text-align: center;">
                        <h1 style="color: #ffffff; margin: 0; font-size: 32px; font-weight: 700;">🎉 Congratulations!</h1>
                        <p style="color: #fff; margin: 15px 0 0 0; font-size: 18px; font-weight: 600;">{goal_name}</p>
                    </div>
                    
                    <!-- Main Content -->
                    <div style="padding: 40px 30px; text-align: center;">
                        <h2 style="color: #FFA500; margin-top: 0; font-size: 24px;">Amazing Work, {user_name}! 🌟</h2>
                        
                        <p style="font-size: 16px; line-height: 1.6; color: #555; margin: 20px 0;">
                            You've successfully achieved your goal! Your dedication and consistency are truly inspiring.
                        </p>
                        
                        <div style="background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%); padding: 25px; margin: 30px 0; border-radius: 12px; border: 2px solid #FFD700;">
                            <p style="margin: 0; color: #555; font-size: 15px; line-height: 1.8;">
                                {achievement_details}
                            </p>
                        </div>
                        
                        <div style="margin: 30px 0;">
                            <p style="font-size: 48px; margin: 0;">🏆</p>
                        </div>
                        
                        <p style="font-size: 16px; line-height: 1.6; color: #555; font-style: italic;">
                            "Success is the sum of small efforts repeated day in and day out."
                        </p>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="http://localhost:5173/app/tracker" style="display: inline-block; background-color: #FFA500; color: #ffffff; padding: 14px 32px; text-decoration: none; border-radius: 8px; font-size: 16px; font-weight: 600; box-shadow: 0 2px 4px rgba(0,0,0,0.2);">
                                Set Your Next Goal →
                            </a>
                        </div>
                        
                        <p style="font-size: 14px; line-height: 1.6; color: #666; margin-top: 30px;">
                            Keep up the fantastic work! Your wellness journey continues! 🌿
                        </p>
                    </div>
                    
                    <!-- Footer -->
                    <div style="background-color: #f5f5f5; padding: 25px 30px; text-align: center; border-top: 1px solid #e0e0e0;">
                        <p style="margin: 0; font-size: 13px; color: #888;">
                            This email was sent to <strong>{to_email}</strong>
                        </p>
                        <p style="margin: 10px 0 0 0; font-size: 12px; color: #999;">
                            © 2026 Dhanvantari - Holistic Health & Wellness Platform
                        </p>
                    </div>
                </div>
            </body>
        </html>
        """

        msg = MIMEMultipart()
        msg['From'] = self.smtp_user
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(html, 'html'))

        try:
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            print(f"✅ Successfully sent goal achievement email to {to_email}")
            return True
        except Exception as e:
            print(f"❌ Failed to send goal achievement email: {e}")
            return False

    def send_health_reminder(self, to_email: str, user_name: str, reminder_type: str, message: str):
        """
        Send health reminder emails (water, exercise, sleep, etc.)
        """
        if not self.smtp_user or not self.smtp_password:
            print("Warning: SMTP credentials not set. Skipping health reminder.")
            return False

        reminder_icons = {
            'water': '💧',
            'exercise': '💪',
            'sleep': '😴',
            'diet': '🍃',
            'meditation': '🧘'
        }
        
        icon = reminder_icons.get(reminder_type, '🔔')
        subject = f"{icon} Health Reminder: {reminder_type.title()}"
        
        html = f"""
        <html>
            <body style="font-family: 'Arial', sans-serif; color: #333; background-color: #f4f4f4; margin: 0; padding: 20px;">
                <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 10px rgba(0,0,0,0.05); padding: 40px;">
                    
                    <h1 style="color: #1565c0; margin-bottom: 10px; font-size: 24px; text-align: center;">Daily Health Check-In</h1>

                    <p style="font-size: 16px; color: #333; margin-top: 20px;">
                      Hello <strong>{user_name}</strong>,
                    </p>

                    <p style="font-size: 15px; color: #555; line-height: 1.6;">
                      This is your daily reminder to update your health status in <strong>Dhanvantri AI</strong>.
                    </p>

                    <p style="font-size: 15px; color: #555; line-height: 1.6;">
                      Regular tracking helps the AI understand your symptoms better and provide more accurate guidance.
                    </p>
                    
                    <div style="background-color: #e3f2fd; padding: 15px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #1565c0;">
                        <p style="margin: 0; color: #1565c0; font-weight: bold;">Reminder Type: {reminder_type.title()}</p>
                        <p style="margin: 5px 0 0 0; color: #555; font-size: 14px;">{message}</p>
                    </div>

                    <div style="text-align: center; margin: 35px 0;">
                      <a href="http://localhost:3000"
                         style="background: #1565c0; color: white; padding: 14px 28px;
                                text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 16px;">
                        Update Today’s Health Status
                      </a>
                    </div>

                    <p style="font-size: 14px; color: #777; text-align: center;">
                      Consistency is key to better health insights.
                    </p>

                    <hr style="border: none; border-top: 1px solid #eee; margin: 25px 0;">

                    <p style="font-size: 13px; color: #999; text-align: center; line-height: 1.5;">
                      Wishing you good health,<br>
                      Team Dhanvantri AI
                    </p>
                </div>
            </body>
        </html>
        """

        msg = MIMEMultipart()
        msg['From'] = self.smtp_user
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(html, 'html'))

        try:
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            print(f"✅ Successfully sent health reminder to {to_email}")
            return True
        except Exception as e:
            print(f"❌ Failed to send health reminder: {e}")
            return False

    def send_custom_update(self, to_email: str, user_name: str, subject: str, message: str, cta_text: str = None, cta_link: str = None):
        """
        Send custom update/announcement emails to users
        """
        if not self.smtp_user or not self.smtp_password:
            print("Warning: SMTP credentials not set. Skipping custom update.")
            return False

        cta_button = ""
        if cta_text and cta_link:
            cta_button = f"""
            <div style="text-align: center; margin: 30px 0;">
                <a href="{cta_link}" style="display: inline-block; background-color: #4CAF50; color: #ffffff; padding: 14px 32px; text-decoration: none; border-radius: 8px; font-size: 16px; font-weight: 600; box-shadow: 0 2px 4px rgba(0,0,0,0.2);">
                    {cta_text} →
                </a>
            </div>
            """
        
        html = f"""
        <html>
            <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #333; background-color: #f5f5f5; margin: 0; padding: 0;">
                <div style="max-width: 600px; margin: 30px auto; background-color: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <!-- Header -->
                    <div style="background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%); padding: 30px 20px; text-align: center;">
                        <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 700;">📢 Update from Dhanvantari</h1>
                    </div>
                    
                    <!-- Main Content -->
                    <div style="padding: 40px 30px;">
                        <h2 style="color: #2E7D32; margin-top: 0; font-size: 22px;">Hi {user_name}! 🙏</h2>
                        
                        <h3 style="color: #333; font-size: 20px; margin: 20px 0;">{subject}</h3>
                        
                        <div style="font-size: 16px; line-height: 1.8; color: #555;">
                            {message}
                        </div>
                        
                        {cta_button}
                        
                        <p style="font-size: 14px; line-height: 1.6; color: #666; margin-top: 30px;">
                            Thank you for being part of our wellness community! 🌿
                        </p>
                    </div>
                    
                    <!-- Footer -->
                    <div style="background-color: #f5f5f5; padding: 25px 30px; text-align: center; border-top: 1px solid #e0e0e0;">
                        <p style="margin: 0; font-size: 13px; color: #888;">
                            This email was sent to <strong>{to_email}</strong>
                        </p>
                        <p style="margin: 10px 0 0 0; font-size: 12px; color: #999;">
                            © 2026 Dhanvantari - Holistic Health & Wellness Platform
                        </p>
                    </div>
                </div>
            </body>
        </html>
        """

        msg = MIMEMultipart()
        msg['From'] = self.smtp_user
        msg['To'] = to_email
        msg['Subject'] = f"📢 {subject}"
        msg.attach(MIMEText(html, 'html'))

        try:
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            print(f"✅ Successfully sent custom update to {to_email}")
            return True
        except Exception as e:
            print(f"❌ Failed to send custom update: {e}")
            return False

