import { Component, inject, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { DocumentService } from '../../services/document.service';
import { DocumentExtraction } from '../../models/document.model';

@Component({
  selector: 'app-document-list',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './document-list.component.html',
  styleUrls: ['./document-list.component.scss']
})
export class DocumentListComponent implements OnInit {
  private docService = inject(DocumentService);
  private router = inject(Router);

  readonly documents = signal<DocumentExtraction[]>([]);
  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly page = signal(1);
  readonly pageSize = signal(20);
  readonly totalPages = signal(0);
  readonly totalCount = signal(0);

  ngOnInit() {
    this.loadDocuments();
  }

  loadDocuments() {
    this.loading.set(true);
    this.docService.getAll(this.page(), this.pageSize()).subscribe({
      next: (res) => {
        this.documents.set(res.data);
        this.totalPages.set(res.totalPages);
        this.totalCount.set(res.totalCount);
        this.loading.set(false);
      },
      error: () => {
        this.error.set('Erro ao carregar documentos.');
        this.loading.set(false);
      }
    });
  }

  goToPage(p: number) {
    if (p < 1 || p > this.totalPages()) return;
    this.page.set(p);
    this.loadDocuments();
  }

  viewDetail(id: string) {
    this.router.navigate(['/documents', id]);
  }

  deleteDoc(event: Event, id: string) {
    event.stopPropagation();
    if (confirm('Tem certeza que deseja excluir este documento?')) {
      this.docService.delete(id).subscribe(() => this.loadDocuments());
    }
  }

  goBack() {
    this.router.navigate(['/']);
  }
}
