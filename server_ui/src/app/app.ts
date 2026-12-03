import { Component, signal, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { HttpService } from '../services/http.service';
import { SHARED_UI } from './shared-ui';
import { NzMenuModule } from 'ng-zorro-antd/menu';
import { NzBreadCrumbModule } from 'ng-zorro-antd/breadcrumb';



type MyType = {
  id: string;
  name: string;
}

@Component({
  imports: [
    RouterOutlet,
    NzMenuModule,
    NzBreadCrumbModule,
    SHARED_UI,
  ],
  selector: 'app-root',
  styleUrl: './app.scss',
  templateUrl: './app.html',
})
export class App {

  private httpService = inject(HttpService);
  public isCollapsed = false;
  protected readonly date = new Date();

  private http = inject(HttpClient);
  protected readonly title = signal('server-ui');
  public some: any;

  public async testFetch() {
    const response = await this.httpService.get<MyType[]>('/systems');
    console.log(123, response);
  }

  public testBtn() {
    console.log('some click')
  }

}
