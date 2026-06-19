import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet],
  template: '\u003capp-layout\u003e\u003c/app-layout\u003e',
  styleUrl: './app.scss'
})
export class App {
  title = 'OCR Document Extractor';
}
