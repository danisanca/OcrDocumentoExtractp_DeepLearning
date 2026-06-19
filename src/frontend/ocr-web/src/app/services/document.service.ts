import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { DocumentExtraction, PagedResult } from '../models/document.model';

@Injectable({
  providedIn: 'root'
})
export class DocumentService {
  private readonly apiUrl = '/api';  // proxy pelo nginx

  constructor(private http: HttpClient) {}

  getAll(page = 1, pageSize = 20): Observable<PagedResult<DocumentExtraction>> {
    const params = new HttpParams()
      .set('page', page.toString())
      .set('pageSize', pageSize.toString());
    return this.http.get<PagedResult<DocumentExtraction>>(`${this.apiUrl}/documents`, { params });
  }

  getById(id: string): Observable<DocumentExtraction> {
    return this.http.get<DocumentExtraction>(`${this.apiUrl}/documents/${id}`);
  }

  upload(file: File): Observable<DocumentExtraction> {
    const formData = new FormData();
    formData.append('file', file, file.name);
    return this.http.post<DocumentExtraction>(`${this.apiUrl}/documents/upload`, formData);
  }

  delete(id: string): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/documents/${id}`);
  }
}
