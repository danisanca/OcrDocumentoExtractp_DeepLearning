import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { DocumentService } from '../../services/document.service';
import { DocumentExtraction } from '../../models/document.model';

@Component({
  selector: 'app-upload',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './upload.component.html',
  styleUrls: ['./upload.component.scss']
})
export class UploadComponent {
  private docService = inject(DocumentService);
  private router = inject(Router);

  readonly dragging = signal(false);
  readonly uploading = signal(false);
  readonly progress = signal(0);
  readonly error = signal<string | null>(null);
  readonly previewUrl = signal<string | null>(null);
  readonly result = signal<DocumentExtraction | null>(null);

  onDragOver(event: DragEvent) {
    event.preventDefault();
    event.stopPropagation();
    this.dragging.set(true);
  }

  onDragLeave(event: DragEvent) {
    event.preventDefault();
    event.stopPropagation();
    this.dragging.set(false);
  }

  onDrop(event: DragEvent) {
    event.preventDefault();
    event.stopPropagation();
    this.dragging.set(false);
    const files = event.dataTransfer?.files;
    if (files && files.length > 0) {
      this.handleFile(files[0]);
    }
  }

  onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      this.handleFile(input.files[0]);
    }
  }

  private handleFile(file: File) {
    if (!file.type.startsWith('image/')) {
      this.error.set('Apenas imagens sao aceitas (JPG, PNG).');
      return;
    }
    if (file.size > 20 * 1024 * 1024) {
      this.error.set('Arquivo muito grande. Maximo 20MB.');
      return;
    }
    this.error.set(null);
    this.previewUrl.set(URL.createObjectURL(file));
    this.uploadFile(file);
  }

  private uploadFile(file: File) {
    this.uploading.set(true);
    this.progress.set(30);
    this.docService.upload(file).subscribe({
      next: (res) => {
        this.progress.set(100);
        this.result.set(res);
        this.uploading.set(false);
      },
      error: (err) => {
        this.error.set(err.error?.detail || 'Erro ao processar documento.');
        this.uploading.set(false);
      }
    });
  }

  clear() {
    this.previewUrl.set(null);
    this.result.set(null);
    this.error.set(null);
    this.progress.set(0);
  }

  viewHistory() {
    this.router.navigate(['/documents']);
  }

  getFields(fields: string | Record<string, unknown>): Array<{key: string; value: string}> {
    let obj: Record<string, unknown>;
    if (typeof fields === 'string') {
      try { obj = JSON.parse(fields); }
      catch { obj = {}; }
    } else {
      obj = fields;
    }
    return Object.entries(obj).map(([key, value]) => ({ key, value: String(value) }));
  }

  getRegionsCount(regions: string | unknown[]): number {
    if (typeof regions === 'string') {
      try { return JSON.parse(regions).length; }
      catch { return 0; }
    }
    return Array.isArray(regions) ? regions.length : 0;
  }
}
