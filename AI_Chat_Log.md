# AI Chat Log – Smart Plant Monitor

Generative AI was used during the Smart Plant Monitor project for explanations, guidance and troubleshooting. The following records summarise the main conversations and how AI was used.

## Conversation 1 – 18 October 2026: Understanding the technologies

**My question:**

I'm working on a Smart Plant Monitor using a Raspberry Pi 5. Can you explain what FastAPI is, what it is used for and how it would work in my project? Also, explain Jinja2 and MQTT in simple terms.

**AI response:**

FastAPI is a Python framework used to build web applications and APIs. In this project, it can handle communication between the Raspberry Pi and the website. Jinja2 is used to display information on the website, while MQTT allows the Raspberry Pi to send sensor readings to the application. Together, these technologies allow the system to collect plant information and display it on a dashboard.

## Conversation 2 – 30 November 2026: Password security

**My question:**

I have a development user setup script, but the password is currently written directly into the code. Is this a secure way to handle passwords? How could I improve it?

**AI response:**

Writing passwords directly into code is not recommended because anyone with access to the source code could see them. A better approach is to ask the user to enter the password when running the script or use environment variables. Passwords should also be securely hashed rather than stored as plain text.

## Conversation 3 – 3 December 2026: Prototype development

**My question:**

I want to test my Smart Plant Monitor before the physical circuit is fully completed. How can I test the sensor readings and MQTT communication without having all the hardware connected? I would also like to improve the appearance of the website.

**AI response:**

You can use simulated sensor readings to test the application before connecting the physical hardware. MQTT can be used to send these readings to the web application, where they can be stored and displayed. Once the hardware is ready, the simulated readings can be replaced with real sensor data. The website can also be improved through changes to its CSS, colours and layout.

## Conversation 4 – 4 December 2026: AWS deployment

**My question:**

I want to deploy my Smart Plant Monitor using AWS, but I have never used AWS before. Can you explain the process step by step and what I need to set up?

**AI response:**

The application can be hosted on an AWS EC2 instance, which provides a virtual server. You would need to create an AWS account, launch an EC2 instance, configure the security settings and connect to the server. Nginx can be used to handle web traffic, while the application runs as a service. A domain name and SSL certificate can also be configured to allow secure access to the website.

## Work I completed myself

- Chose the project idea and made the design decisions.
- Created the initial starter project and simplified its structure.
- Created and updated the Fritzing circuit diagrams.
- Selected the hardware components based on what I had available.
- Changed the design to remove the automatic watering feature and MCP3008.
- Completed the hardware, architecture, security and deployment documentation.
- Built and tested the physical circuit.
- Made changes to the development password setup.
- Created my AWS account, EC2 instance, security group and Elastic IP.
- Purchased the project domain.
- Connected the Raspberry Pi to the live website and tested the sensors.
- Prepared and recorded the screencast and demonstrated the working prototype.
- Reviewed the application and revised the code so I could explain how it works.

**Note:** The conversations below are summaries of my interactions with AI. They are not exact word-for-word transcripts of the original conversations. The questions and responses have been rewritten to reflect the main topics discussed and the assistance received.