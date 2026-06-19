import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./core/layout/layout.component').then(m => m.LayoutComponent),
    children: [
      { path: '', loadComponent: () => import('./features/upload/upload.component').then(m => m.UploadComponent) },
      { path: 'documents', loadComponent: () => import('./features/documents/document-list.component').then(m => m.DocumentListComponent) }
    ]
  },
  { path: '**', redirectTo: '' }
];
