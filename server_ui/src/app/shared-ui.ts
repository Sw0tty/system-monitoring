import { NzButtonModule } from 'ng-zorro-antd/button';
import { NzIconModule } from 'ng-zorro-antd/icon';
import { NzLayoutModule } from 'ng-zorro-antd/layout';
import { AppContentLayoutComponent } from '../components/app-content-layout/app-content-layout.component';
import { ItemsListComponents } from '../components/items-list/items-list.component';
import { RouterLink } from '@angular/router';
import { NzCardModule } from 'ng-zorro-antd/card';


export const SHARED_UI = [
    NzButtonModule,
    NzIconModule,
    NzLayoutModule,
    AppContentLayoutComponent,
    ItemsListComponents,
    RouterLink,
    NzCardModule,
] as const;
