import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

class VideoOverlayApp:
    def __init__(self, master):
        self.master = master
        master.configure(bg="#f2f2f2")  # Fondo general
        default_font = ("Segoe UI", 10)

        master.title("Superposición de imagen y video")
        
        self.route_imagen = ""
        self.route_video1 = ""
        self.route_video2 = ""
        self.capture1 = None
        self.capture2 = None
        self.capture_camara = None
        self.rectangulos_detectados = []
        self.imagen_base = None 

        self.marco_seleccion = tk.Frame(master)
        self.marco_seleccion.pack(pady=10)

        self.marco_fuentes = tk.Frame(master)
        self.marco_fuentes.pack(pady=5)

        self.marco_resultado = tk.Frame(master)
        self.marco_resultado.pack(pady=5)

        tk.Label(self.marco_seleccion, text="Seleccionar Archivos:", font=default_font, bg="#f2f2f2").pack()

        self.label_imagen = tk.Label(self.marco_seleccion, text="Imagen seleccionada: Ninguna")
        self.label_imagen.pack(pady=2)
        tk.Button(self.marco_seleccion, text="Seleccionar Imagen", font=default_font, bg="#007ACC", fg="white", command=self.seleccionar_imagen).pack(pady=1)

        self.label_video1 = tk.Label(self.marco_seleccion, text="Video 1: Ninguno")
        self.label_video1.pack(pady=2)
        tk.Button(self.marco_seleccion, text="Seleccionar Video 1", font=default_font, bg="#007ACC", fg="white", command=self.seleccionar_video1).pack(pady=1)
        
        self.label_video2 = tk.Label(self.marco_seleccion, text="Video 2: Ninguno")
        self.label_video2.pack(pady=2)
        tk.Button(self.marco_seleccion, text="Seleccionar Video 2", font=default_font, bg="#007ACC", fg="white", command=self.seleccionar_video2).pack(pady=1)

        
        self.btn_ejecutar = tk.Button(self.marco_seleccion, text="Iniciar Superposición", font=default_font, bg="#007ACC", fg="white", command=self.ejecutar_superposicion)
        self.btn_ejecutar.pack(pady=10)

        
        tk.Label(self.marco_fuentes, text="Fuentes de Entrada:", font=default_font, bg="#f2f2f2").grid(row=0, columnspan=3, pady=5)

        self.label_original_title = tk.Label(self.marco_fuentes, text="Imagen Original", font=default_font, bg="#f2f2f2")
        self.label_original_title.grid(row=1, column=0, padx=5, pady=5)
        self.label_original = tk.Label(self.marco_fuentes)
        self.label_original.grid(row=2, column=0, padx=5, pady=5)

        self.label_video1_preview_title = tk.Label(self.marco_fuentes, text="Video 1", font=default_font, bg="#f2f2f2")
        self.label_video1_preview_title.grid(row=1, column=1, padx=5, pady=5)
        self.label_video1_preview = tk.Label(self.marco_fuentes)
        self.label_video1_preview.grid(row=2, column=1, padx=5, pady=5)

        self.label_camara_preview_title = tk.Label(self.marco_fuentes, text="Cámara", font=default_font, bg="#f2f2f2")
        self.label_camara_preview_title.grid(row=1, column=2, padx=5, pady=5)
        self.label_camara_preview = tk.Label(self.marco_fuentes)
        self.label_camara_preview.grid(row=2, column=2, padx=5, pady=5)
        
        self.label_video2_preview_title = tk.Label(self.marco_fuentes, text="Video 2", font=default_font, bg="#f2f2f2")
        self.label_video2_preview_title.grid(row=3, column=1, padx=5, pady=5)
        self.label_video2_preview = tk.Label(self.marco_fuentes)
        self.label_video2_preview.grid(row=4, column=1, padx=5, pady=5)

        
        tk.Label(self.marco_resultado, text="Resultado Superpuesto:", font=default_font, bg="#f2f2f2").pack(pady=5)
        self.label_resultado = tk.Label(self.marco_resultado)
        self.label_resultado.pack(padx=5, pady=5)

        
        self.is_running = False
        self.update_id = None

    def seleccionar_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar Imagen",
            filetypes=[("Archivos de Imagen", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )
        if ruta:
            self.route_imagen = ruta
            self.label_imagen.config(text=f"Imagen seleccionada: {ruta.split('/')[-1]}")
            
            
            self.imagen_base = cv2.imread(self.route_imagen)
            if self.imagen_base is not None:
                img_tk = self.convert_cv_to_tk(self.imagen_base, max_size=(300, 200))
                self.label_original.config(image=img_tk)
                self.label_original.image = img_tk
            else:
                messagebox.showerror("Error", f"No se logro cargar la imagen desde {self.ruta_imagen}")
                self.route_imagen = "" 

    def seleccionar_video1(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo de Video 1",
            filetypes=[("Archivos de Video", "*.mp4 *.avi *.mov *.mkv")]
        )
        if ruta:
            self.route_video1 = ruta
            self.label_video1.config(text=f"Video 1: {ruta.split('/')[-1]}")

    def seleccionar_video2(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo de Video 2",
            filetypes=[("Archivos de Video", "*.mp4 *.avi *.mov *.mkv")]
        )
        if ruta:
            self.route_video2 = ruta
            self.label_video2.config(text=f"Video 2: {ruta.split('/')[-1]}")

    def ejecutar_superposicion(self):
        if self.is_running:
            messagebox.showinfo("Información", "La superposición se encuentra en ejecución.")
            return

       
        if not self.route_imagen:
            messagebox.showwarning("Advertencia", "Por favor, seleccione una imagen.")
            return
        if not self.route_video1:
            messagebox.showwarning("Advertencia", "Por favor, seleccione el Video 1.")
            return
        if not self.route_video2:
            messagebox.showwarning("Advertencia", "Por favor, seleccione el Video 2.")
            return
        
        
        self._clean_up_resources(show_message=False)

        
        self.capture1 = cv2.VideoCapture(self.route_video1)
        if not self.capture1.isOpened():
            messagebox.showerror("Error", f"No se logro abrir el Video 1 desde {self.route_video1}")
            self._clean_up_resources(show_message=False) 
            return

        self.capture2 = cv2.VideoCapture(self.route_video2)
        if not self.capture2.isOpened():
            messagebox.showerror("Error", f"No se logro abrir el Video 2 desde {self.route_video2}")
            self._clean_up_resources(show_message=False)
            return

        self.capture_camara = cv2.VideoCapture(0) 
        if not self.capture_camara.isOpened():
            messagebox.showerror("Error", "No fue posible acceder a la cámara. Verifica que esté conectada y no esté siendo utilizada por otra aplicación.")
            self._clean_up_resources(show_message=False)
            return

        if self.imagen_base is None: 
            self.imagen_base = cv2.imread(self.route_imagen)
            if self.imagen_base is None:
                messagebox.showerror("Error", f"No fue posible cargar la imagen base desde {self.route_imagen}")
                self._clean_up_resources(show_message=False)
                return

        
        gris = cv2.cvtColor(self.imagen_base, cv2.COLOR_BGR2GRAY)
        gris_desenfocado = cv2.GaussianBlur(gris, (5, 5), 0)
        bordes = cv2.Canny(gris_desenfocado, 50, 150)
        contornos, _ = cv2.findContours(bordes.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        self.rectangulos_detectados = []
        for contorno in contornos:
            perimetro = cv2.arcLength(contorno, True)
            aproximacion = cv2.approxPolyDP(contorno, 0.04 * perimetro, True)
            if len(aproximacion) == 4:
                area_contorno = cv2.contourArea(contorno)
                x, y, w, h = cv2.boundingRect(aproximacion)
                area_rect_delimitador = w * h
                if cv2.isContourConvex(aproximacion) and (area_contorno / area_rect_delimitador > 0.8):
                    if w > 30 and h > 30 and w < self.imagen_base.shape[1] - 10 and h < self.imagen_base.shape[0] - 10:
                        self.rectangulos_detectados.append((x, y, w, h))

        if not self.rectangulos_detectados:
            messagebox.showinfo("Información", "La imagen no contiene ningún rectángulo que cumpla con los criterios requeridos.")
            self._clean_up_resources(show_message=False) 
            return

        
        messagebox.showinfo("Información", f"Se detectaron {len(self.rectangulos_detectados)} rectángulos. Iniciando superposición...")
        self.is_running = True
        self.update_frames() 

    def update_frames(self):
        if not self.is_running:
            self._clean_up_resources(show_message=False) 
            return

        ret1, frame_video1 = self.capture1.read()
        ret2, frame_video2 = self.capture2.read()
        ret_camara, frame_camara = self.capture_camara.read()

        
        if not ret1:
            self.capture1.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret1, frame_video1 = self.capture1.read()
            if not ret1: 
                messagebox.showerror("Error", "Se produjo un problema al acceder o retroceder el Video 1. Deteniendo la operación.")
                self.stop_execution(show_message=True) 
                return

        if not ret2:
            self.capture2.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret2, frame_video2 = self.capture2.read()
            if not ret2: 
                messagebox.showerror("Error", "Se produjo un problema al acceder o retroceder el Video 2. Deteniendo la operación.")
                self.stop_execution(show_message=True)
                return

        if not ret_camara:
            messagebox.showerror("Error", "Se produjo un problema al leer un frame de la cámara. Deteniendo la operación.")
            self.stop_execution(show_message=True)
            return

        imagen_actualizada = self.imagen_base.copy()

        
        sources = [frame_video1, frame_video2, frame_camara]
        num_sources = len(sources)

        for i, (x_rect, y_rect, w_rect, h_rect) in enumerate(self.rectangulos_detectados):
            current_frame_source = sources[i % num_sources]
            
            if current_frame_source is None:
                frame_source_redimensionado = np.zeros((h_rect, w_rect, 3), dtype=np.uint8)
            else:
                try:
                    frame_source_redimensionado = cv2.resize(current_frame_source, (w_rect, h_rect))
                except cv2.error:
                    frame_source_redimensionado = np.zeros((h_rect, w_rect, 3), dtype=np.uint8)

            if (y_rect + h_rect <= imagen_actualizada.shape[0] and
                x_rect + w_rect <= imagen_actualizada.shape[1] and
                y_rect >= 0 and x_rect >= 0):
                imagen_actualizada[y_rect:y_rect+h_rect, x_rect:x_rect+w_rect] = frame_source_redimensionado

        
        max_preview_size_small = (200, 150)
        max_preview_size_large = (600, 400)

        

        if frame_video1 is not None:
            video1_tk = self.convert_cv_to_tk(frame_video1, max_size=max_preview_size_small)
            self.label_video1_preview.config(image=video1_tk)
            self.label_video1_preview.image = video1_tk

        if frame_video2 is not None:
            video2_tk = self.convert_cv_to_tk(frame_video2, max_size=max_preview_size_small)
            self.label_video2_preview.config(image=video2_tk)
            self.label_video2_preview.image = video2_tk

        if frame_camara is not None:
            camara_tk = self.convert_cv_to_tk(frame_camara, max_size=max_preview_size_small)
            self.label_camara_preview.config(image=camara_tk)
            self.label_camara_preview.image = camara_tk
        
        if imagen_actualizada is not None:
            resultado_tk = self.convert_cv_to_tk(imagen_actualizada, max_size=max_preview_size_large)
            self.label_resultado.config(image=resultado_tk)
            self.label_resultado.image = resultado_tk

        
        self.update_id = self.master.after(30, self.update_frames)

    def stop_execution(self, show_message=True):
        """
        Detiene el bucle de actualización y libera recursos.
        show_message: Booleano para controlar si se muestra el messagebox de "detenido".
        """
        if self.update_id:
            self.master.after_cancel(self.update_id)
            self.update_id = None
        
        self._clean_up_resources(show_message=False) 

        if show_message:
            messagebox.showinfo("Información", "La superposición ha sido detenida.")

    def _clean_up_resources(self, show_message=False):
        """
        Libera los objetos VideoCapture y reinicia variables.
        Esta es una función interna y no muestra mensajes de "detenido" por sí misma.
        """
        if self.capture1 is not None:
            self.capture1.release()
            self.capture1 = None
        if self.capture2 is not None:
            self.capture2.release()
            self.capture2 = None
        if self.capture_camara is not None:
            self.capture_camara.release()
            self.capture_camara = None
        
        self.is_running = False
        self.rectangulos_detectados = [] 

        
        self.label_video1_preview.config(image='')
        self.label_video1_preview.image = None
        self.label_video2_preview.config(image='')
        self.label_video2_preview.image = None
        self.label_camara_preview.config(image='')
        self.label_camara_preview.image = None
        self.label_resultado.config(image='')
        self.label_resultado.image = None
        

    def convert_cv_to_tk(self, cv_image, max_size=None):
        """
        Convierte una imagen de OpenCV (BGR) a un formato compatible con Tkinter (PhotoImage).
        Opcionalmente, redimensiona la imagen para que no sea demasiado grande.
        """
        if cv_image is None or cv_image.size == 0:
            return ImageTk.PhotoImage(Image.new('RGB', (100, 100), color = 'gray'))

        rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb_image)

        if max_size:
            pil_image.thumbnail(max_size, Image.Resampling.LANCZOS)

        tk_image = ImageTk.PhotoImage(pil_image)
        return tk_image

    def on_closing(self):
        """Maneja el cierre de la ventana principal para liberar recursos."""
        if messagebox.askokcancel("Salir", "¿Estás seguro de que quieres salir?"):
            self.stop_execution(show_message=False) 
            self.master.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    # Configurar tamaño y centrar ventana
    window_width = 1200
    window_height = 1000

    # Obtener dimensiones de la pantalla
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    # Calcular posición para centrar
    x_position = int((screen_width - window_width) / 2)
    y_position = int((screen_height - window_height) / 2)

    # Aplicar tamaño y posición
    root.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")

    app = VideoOverlayApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
