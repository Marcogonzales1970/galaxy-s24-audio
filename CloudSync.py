import os
import json
import pickle
import base64
from datetime import datetime
import threading
import requests
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
import dropbox
from dropbox.exceptions import AuthError, ApiError
import tkinter as tk
from tkinter import messagebox, simpledialog
import io

class CloudSyncManager:
    def __init__(self):
        # Scopes para Google Drive
        self.SCOPES = ['https://www.googleapis.com/auth/drive.file']

        # Configuración
        self.config_file = 'cloud_config.json'
        self.credentials_file = 'cloud_credentials.json'

        # Estados de conexión
        self.google_drive_connected = False
        self.dropbox_connected = False
        self.onedrive_connected = False

        # Servicios
        self.drive_service = None
        self.dropbox_client = None

        # Callbacks para actualizar UI
        self.status_callback = None
        self.progress_callback = None

        self.load_configuration()

    def load_configuration(self):
        """Cargar configuración de la nube"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)

                # Verificar conexiones existentes
                if config.get('google_drive_token'):
                    self.setup_google_drive_from_config(config['google_drive_token'])

                if config.get('dropbox_token'):
                    self.setup_dropbox_from_config(config['dropbox_token'])

        except Exception as e:
            print(f"Error cargando configuración: {e}")

    def save_configuration(self):
        """Guardar configuración de la nube"""
        config = {}

        # Guardar tokens de forma segura
        if self.google_drive_connected and hasattr(self, 'google_creds'):
            config['google_drive_token'] = self.google_creds.to_json()

        if self.dropbox_connected and hasattr(self, 'dropbox_token'):
            config['dropbox_token'] = self.dropbox_token

        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error guardando configuración: {e}")

    # ==================== GOOGLE DRIVE ====================

    def setup_google_drive(self, credentials_path=None):
        """Configurar conexión con Google Drive"""
        try:
            creds = None

            # Cargar credenciales existentes
            if os.path.exists('token_drive.pickle'):
                with open('token_drive.pickle', 'rb') as token:
                    creds = pickle.load(token)

            # Si no hay credenciales válidas, obtener nuevas
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not credentials_path:
                        credentials_path = self.request_credentials_file()

                    if credentials_path and os.path.exists(credentials_path):
                        flow = InstalledAppFlow.from_client_secrets_file(
                            credentials_path, self.SCOPES)
                        creds = flow.run_local_server(port=0)
                    else:
                        raise Exception("Archivo de credenciales no encontrado")

                # Guardar credenciales
                with open('token_drive.pickle', 'wb') as token:
                    pickle.dump(creds, token)

            # Crear servicio
            self.drive_service = build('drive', 'v3', credentials=creds)
            self.google_creds = creds
            self.google_drive_connected = True

            self.update_status("✅ Google Drive conectado exitosamente")
            self.save_configuration()
            return True

        except Exception as e:
            self.update_status(f"❌ Error conectando Google Drive: {str(e)}")
            return False

    def setup_google_drive_from_config(self, token_json):
        """Configurar Google Drive desde configuración guardada"""
        try:
            creds = Credentials.from_authorized_user_info(json.loads(token_json))

            if creds.expired and creds.refresh_token:
                creds.refresh(Request())

            self.drive_service = build('drive', 'v3', credentials=creds)
            self.google_creds = creds
            self.google_drive_connected = True

            return True
        except Exception as e:
            print(f"Error configurando Google Drive: {e}")
            return False

    def upload_to_google_drive(self, file_path, folder_name="AudioLearning"):
        """Subir archivo a Google Drive"""
        if not self.google_drive_connected:
            self.update_status("❌ Google Drive no está conectado")
            return None

        try:
            # Crear carpeta si no existe
            folder_id = self.get_or_create_drive_folder(folder_name)

            # Metadata del archivo
            file_metadata = {
                'name': os.path.basename(file_path),
                'parents': [folder_id]
            }

            # Subir archivo
            media = MediaFileUpload(file_path, resumable=True)
            file = self.drive_service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id'
            ).execute()

            self.update_status(f"✅ Archivo subido a Google Drive: {os.path.basename(file_path)}")
            return file.get('id')

        except Exception as e:
            self.update_status(f"❌ Error subiendo a Google Drive: {str(e)}")
            return None

    def download_from_google_drive(self, file_id, download_path):
        """Descargar archivo de Google Drive"""
        if not self.google_drive_connected:
            return False

        try:
            request = self.drive_service.files().get_media(fileId=file_id)
            fh = io.BytesIO()
            downloader = MediaIoBaseDownload(fh, request)

            done = False
            while done is False:
                status, done = downloader.next_chunk()
                if self.progress_callback:
                    self.progress_callback(int(status.progress() * 100))

            # Guardar archivo
            with open(download_path, 'wb') as f:
                f.write(fh.getvalue())

            self.update_status(f"✅ Archivo descargado: {os.path.basename(download_path)}")
            return True

        except Exception as e:
            self.update_status(f"❌ Error descargando: {str(e)}")
            return False

    def get_or_create_drive_folder(self, folder_name):
        """Obtener o crear carpeta en Google Drive"""
        try:
            # Buscar carpeta existente
            results = self.drive_service.files().list(
                q=f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder'",
                fields="files(id, name)"
            ).execute()

            folders = results.get('files', [])

            if folders:
                return folders[0]['id']
            else:
                # Crear nueva carpeta
                folder_metadata = {
                    'name': folder_name,
                    'mimeType': 'application/vnd.google-apps.folder'
                }

                folder = self.drive_service.files().create(
                    body=folder_metadata,
                    fields='id'
                ).execute()

                return folder.get('id')

        except Exception as e:
            print(f"Error con carpeta Drive: {e}")
            return None

    def list_drive_files(self, folder_name="AudioLearning"):
        """Listar archivos en Google Drive"""
        if not self.google_drive_connected:
            return []

        try:
            folder_id = self.get_or_create_drive_folder(folder_name)

            results = self.drive_service.files().list(
                q=f"'{folder_id}' in parents",
                fields="files(id, name, modifiedTime, size)"
            ).execute()

            return results.get('files', [])

        except Exception as e:
            self.update_status(f"❌ Error listando archivos: {str(e)}")
            return []

    # ==================== DROPBOX ====================

    def setup_dropbox(self, app_key=None, app_secret=None):
        """Configurar conexión con Dropbox"""
        try:
            if not app_key:
                app_key = self.request_dropbox_credentials()

            if not app_key:
                raise Exception("Credenciales de Dropbox requeridas")

            # Obtener token de autorización
            auth_flow = dropbox.DropboxOAuth2FlowNoRedirect(app_key, use_pkce=True, token_access_type='offline')

            authorize_url = auth_flow.start()
            print(f"1. Ve a: {authorize_url}")
            print("2. Haz clic en 'Allow' (es posible que tengas que iniciar sesión primero).")
            print("3. Copia el código de autorización.")

            # Solicitar código al usuario
            auth_code = simpledialog.askstring("Autorización Dropbox",
                                             "Pega el código de autorización aquí:")

            if not auth_code:
                raise Exception("Código de autorización requerido")

            oauth_result = auth_flow.finish(auth_code)

            # Crear cliente
            self.dropbox_client = dropbox.Dropbox(oauth2_access_token=oauth_result.access_token)
            self.dropbox_token = oauth_result.access_token
            self.dropbox_connected = True

            self.update_status("✅ Dropbox conectado exitosamente")
            self.save_configuration()
            return True

        except Exception as e:
            self.update_status(f"❌ Error conectando Dropbox: {str(e)}")
            return False

    def setup_dropbox_from_config(self, token):
        """Configurar Dropbox desde configuración guardada"""
        try:
            self.dropbox_client = dropbox.Dropbox(oauth2_access_token=token)
            self.dropbox_token = token
            self.dropbox_connected = True
            return True
        except Exception as e:
            print(f"Error configurando Dropbox: {e}")
            return False

    def upload_to_dropbox(self, file_path, dropbox_path=None):
        """Subir archivo a Dropbox"""
        if not self.dropbox_connected:
            self.update_status("❌ Dropbox no está conectado")
            return False

        try:
            if not dropbox_path:
                dropbox_path = f"/AudioLearning/{os.path.basename(file_path)}"

            with open(file_path, 'rb') as f:
                file_size = os.path.getsize(file_path)

                if file_size <= 150 * 1024 * 1024:  # Archivos < 150MB
                    self.dropbox_client.files_upload(f.read(), dropbox_path, mode=dropbox.files.WriteMode.overwrite)
                else:
                    # Upload grande
                    self.upload_large_file_dropbox(f, dropbox_path, file_size)

            self.update_status(f"✅ Archivo subido a Dropbox: {os.path.basename(file_path)}")
            return True

        except Exception as e:
            self.update_status(f"❌ Error subiendo a Dropbox: {str(e)}")
            return False

    def upload_large_file_dropbox(self, file_obj, dropbox_path, file_size):
        """Subir archivo grande a Dropbox usando sesiones"""
        CHUNK_SIZE = 4 * 1024 * 1024  # 4MB chunks

        session_start_result = self.dropbox_client.files_upload_session_start(
            file_obj.read(CHUNK_SIZE)
        )
        cursor = dropbox.files.UploadSessionCursor(
            session_id=session_start_result.session_id,
            offset=file_obj.tell()
        )

        # Subir chunks
        while file_obj.tell() < file_size:
            if (file_size - file_obj.tell()) <= CHUNK_SIZE:
                # Último chunk
                commit = dropbox.files.CommitInfo(path=dropbox_path, mode=dropbox.files.WriteMode.overwrite)
                self.dropbox_client.files_upload_session_finish(
                    file_obj.read(CHUNK_SIZE), cursor, commit
                )
            else:
                self.dropbox_client.files_upload_session_append_v2(
                    file_obj.read(CHUNK_SIZE), cursor
                )
                cursor.offset = file_obj.tell()

                # Actualizar progreso
                if self.progress_callback:
                    progress = int((file_obj.tell() / file_size) * 100)
                    self.progress_callback(progress)

    def download_from_dropbox(self, dropbox_path, local_path):
        """Descargar archivo de Dropbox"""
        if not self.dropbox_connected:
            return False

        try:
            with open(local_path, 'wb') as f:
                metadata, response = self.dropbox_client.files_download(dropbox_path)
                f.write(response.content)

            self.update_status(f"✅ Archivo descargado: {os.path.basename(local_path)}")
            return True

        except Exception as e:
            self.update_status(f"❌ Error descargando: {str(e)}")
            return False

    def list_dropbox_files(self, folder_path="/AudioLearning"):
        """Listar archivos en Dropbox"""
        if not self.dropbox_connected:
            return []

        try:
            result = self.dropbox_client.files_list_folder(folder_path)
            files = []

            for entry in result.entries:
                if isinstance(entry, dropbox.files.FileMetadata):
                    files.append({
                        'name': entry.name,
                        'path': entry.path_lower,
                        'size': entry.size,
                        'modified': entry.server_modified
                    })

            return files

        except dropbox.exceptions.ApiError as e:
            if e.error.is_path() and e.error.get_path().is_not_found():
                # Crear carpeta si no existe
                try:
                    self.dropbox_client.files_create_folder_v2(folder_path)
                    return []
                except:
                    pass
            self.update_status(f"❌ Error listando archivos Dropbox: {str(e)}")
            return []

    # ==================== SINCRONIZACIÓN ====================

    def sync_progress_data(self, data_file):
        """Sincronizar datos de progreso"""
        if not os.path.exists(data_file):
            return False

        success = False

        # Sincronizar con Google Drive
        if self.google_drive_connected:
            try:
                self.upload_to_google_drive(data_file, "AudioLearning/Progress")
                success = True
            except Exception as e:
                print(f"Error sincronizando con Google Drive: {e}")

        # Sincronizar con Dropbox
        if self.dropbox_connected:
            try:
                dropbox_path = f"/AudioLearning/Progress/{os.path.basename(data_file)}"
                self.upload_to_dropbox(data_file, dropbox_path)
                success = True
            except Exception as e:
                print(f"Error sincronizando con Dropbox: {e}")

        return success

    def sync_audio_file(self, audio_file_path):
        """Sincronizar archivo de audio"""
        if not os.path.exists(audio_file_path):
            return False

        success = False
        filename = os.path.basename(audio_file_path)

        # Verificar tamaño del archivo
        file_size = os.path.getsize(audio_file_path)
        if file_size > 100 * 1024 * 1024:  # > 100MB
            response = messagebox.askyesno(
                "Archivo Grande",
                f"El archivo {filename} es de {file_size/(1024*1024):.1f}MB. "
                "¿Continuar con la subida?"
            )
            if not response:
                return False

        self.update_status(f"🔄 Sincronizando {filename}...")

        # Thread para no bloquear UI
        def sync_thread():
            nonlocal success

            if self.google_drive_connected:
                self.upload_to_google_drive(audio_file_path, "AudioLearning/Audio")
                success = True

            if self.dropbox_connected:
                dropbox_path = f"/AudioLearning/Audio/{filename}"
                self.upload_to_dropbox(audio_file_path, dropbox_path)
                success = True

        threading.Thread(target=sync_thread, daemon=True).start()
        return True

    def download_latest_progress(self, local_path):
        """Descargar últimos datos de progreso"""
        downloaded = False

        # Intentar descargar de Google Drive primero
        if self.google_drive_connected:
            try:
                files = self.list_drive_files("AudioLearning/Progress")
                if files:
                    # Encontrar archivo más reciente
                    latest_file = max(files, key=lambda x: x.get('modifiedTime', ''))

                    download_path = os.path.join(local_path, latest_file['name'])
                    if self.download_from_google_drive(latest_file['id'], download_path):
                        downloaded = True
            except Exception as e:
                print(f"Error descargando de Google Drive: {e}")

        # Si no se descargó de Drive, intentar Dropbox
        if not downloaded and self.dropbox_connected:
            try:
                files = self.list_dropbox_files("/AudioLearning/Progress")
                if files:
                    latest_file = max(files, key=lambda x: x.get('modified'))

                    download_path = os.path.join(local_path, latest_file['name'])
                    if self.download_from_dropbox(latest_file['path'], download_path):
                        downloaded = True
            except Exception as e:
                print(f"Error descargando de Dropbox: {e}")

        return downloaded

    def auto_sync_setup(self, sync_interval_minutes=30):
        """Configurar sincronización automática"""
        def auto_sync():
            # Sincronizar archivos de configuración y progreso
            config_files = ['estudio_progreso.db', 'mobile_learning.db', 'config.json']

            for config_file in config_files:
                if os.path.exists(config_file):
                    self.sync_progress_data(config_file)

            self.update_status("🔄 Sincronización automática completada")

            # Programar próxima sincronización
            threading.Timer(sync_interval_minutes * 60, auto_sync).start()

        # Iniciar primera sincronización en 5 segundos
        threading.Timer(5, auto_sync).start()
        self.update_status(f"⏰ Sincronización automática cada {sync_interval_minutes} minutos")

    # ==================== UTILIDADES ====================

    def request_credentials_file(self):
        """Solicitar archivo de credenciales de Google"""
        from tkinter import filedialog

        return filedialog.askopenfilename(
            title="Seleccionar archivo de credenciales de Google Drive",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

    def request_dropbox_credentials(self):
        """Solicitar credenciales de Dropbox"""
        app_key = simpledialog.askstring(
            "Credenciales Dropbox",
            "Ingresa tu App Key de Dropbox:\n(Obténla en https://www.dropbox.com/developers/apps)"
        )
        return app_key

    def update_status(self, message):
        """Actualizar estado en la UI"""
        print(f"[CloudSync] {message}")
        if self.status_callback:
            self.status_callback(message)

    def set_callbacks(self, status_callback=None, progress_callback=None):
        """Establecer callbacks para actualizar UI"""
        self.status_callback = status_callback
        self.progress_callback = progress_callback

    def get_connection_status(self):
        """Obtener estado de las conexiones"""
        return {
            'google_drive': self.google_drive_connected,
            'dropbox': self.dropbox_connected,
            'onedrive': self.onedrive_connected
        }

    def disconnect_service(self, service_name):
        """Desconectar servicio específico"""
        if service_name == 'google_drive':
            self.google_drive_connected = False
            self.drive_service = None
            if os.path.exists('token_drive.pickle'):
                os.remove('token_drive.pickle')

        elif service_name == 'dropbox':
            self.dropbox_connected = False
            self.dropbox_client = None

        self.save_configuration()
        self.update_status(f"❌ {service_name} desconectado")

    def cleanup(self):
        """Limpiar recursos"""
        try:
            self.save_configuration()
        except Exception as e:
            print(f"Error en cleanup: {e}")


# Ejemplo de uso integrado
class CloudSyncInterface:
    def __init__(self, parent_window):
        self.parent = parent_window
        self.cloud_manager = CloudSyncManager()

        # Configurar callbacks
        self.cloud_manager.set_callbacks(
            status_callback=self.update_status,
            progress_callback=self.update_progress
        )

        self.create_interface()

    def create_interface(self):
        """Crear interfaz de sincronización en la nube"""
        # Esto se integraría en las pestañas existentes
        cloud_frame = tk.LabelFrame(self.parent, text="☁️ Sincronización en la Nube", padding="10")
        cloud_frame.pack(fill="x", padx=10, pady=5)

        # Estado de conexiones
        status_frame = tk.Frame(cloud_frame)
        status_frame.pack(fill="x", pady=5)

        tk.Label(status_frame, text="Estado de Conexiones:").pack(anchor="w")

        self.status_labels = {}
        services = ['Google Drive', 'Dropbox']

        for service in services:
            service_frame = tk.Frame(status_frame)
            service_frame.pack(fill="x", pady=2)

            tk.Label(service_frame, text=f"{service}:").pack(side="left")
            self.status_labels[service] = tk.Label(service_frame, text="❌ Desconectado")
            self.status_labels[service].pack(side="left", padx=10)

            # Botón de conexión
            btn_text = f"Conectar {service}"
            btn_command = self.connect_google_drive if service == 'Google Drive' else self.connect_dropbox

            tk.Button(service_frame, text=btn_text, command=btn_command).pack(side="right")

        # Controles de sincronización
        sync_frame = tk.Frame(cloud_frame)
        sync_frame.pack(fill="x", pady=10)

        tk.Button(sync_frame, text="🔄 Sincronizar Progreso",
                 command=self.sync_progress).pack(side="left", padx=5)
        tk.Button(sync_frame, text="📤 Subir Archivo Actual",
                 command=self.upload_current_file).pack(side="left", padx=5)
        tk.Button(sync_frame, text="📥 Descargar Archivos",
                 command=self.download_files).pack(side="left", padx=5)

        # Barra de progreso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = tk.Progressbar(cloud_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=5)

        # Estado
        self.status_label = tk.Label(cloud_frame, text="Listo para sincronizar")
        self.status_label.pack(anchor="w")

    def connect_google_drive(self):
        """Conectar Google Drive"""
        threading.Thread(target=self.cloud_manager.setup_google_drive, daemon=True).start()

    def connect_dropbox(self):
        """Conectar Dropbox"""
        threading.Thread(target=self.cloud_manager.setup_dropbox, daemon=True).start()

    def sync_progress(self):
        """Sincronizar datos de progreso"""
        files_to_sync = ['estudio_progreso.db', 'config.json', 'mobile_learning.db']

        for file_path in files_to_sync:
            if os.path.exists(file_path):
                self.cloud_manager.sync_progress_data(file_path)

    def upload_current_file(self):
        """Subir archivo actual"""
        # Esta función se integraría con el reproductor principal
        # para obtener el archivo actualmente cargado
        from tkinter import filedialog

        file_path = filedialog.askopenfilename(
            title="Seleccionar archivo para subir",
            filetypes=[("Audio files", "*.mp3 *.wav *.ogg *.m4a *.flac")]
        )

        if file_path:
            threading.Thread(
                target=self.cloud_manager.sync_audio_file,
                args=(file_path,),
                daemon=True
            ).start()

    def download_files(self):
        """Descargar archivos desde la nube"""
        download_dir = filedialog.askdirectory(title="Seleccionar carpeta de descarga")

        if download_dir:
            threading.Thread(
                target=self.cloud_manager.download_latest_progress,
                args=(download_dir,),
                daemon=True
            ).start()

    def update_status(self, message):
        """Actualizar etiqueta de estado"""
        self.status_label.config(text=message)

        # Actualizar estado de conexiones
        status = self.cloud_manager.get_connection_status()

        if status['google_drive']:
            self.status_labels['Google Drive'].config(text="✅ Conectado", fg="green")
        else:
            self.status_labels['Google Drive'].config(text="❌ Desconectado", fg="red")

        if status['dropbox']:
            self.status_labels['Dropbox'].config(text="✅ Conectado", fg="green")
        else:
            self.status_labels['Dropbox'].config(text="❌ Desconectado", fg="red")

    def update_progress(self, progress):
        """Actualizar barra de progreso"""
        self.progress_var.set(progress)


if __name__ == "__main__":
    # Demo de la interfaz
    root = tk.Tk()
    root.title("Demo Cloud Sync")
    root.geometry("600x400")

    cloud_interface = CloudSyncInterface(root)

    root.mainloop()