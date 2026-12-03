import { Routes } from '@angular/router';
import { SystemsListComponent } from '../components/systems-list/systems-list.component';
import { AboutSystemComponent } from '../components/about-system/about-system.component';
import { TasksTemplatesListComponent } from '../components/tasks-templates-list/tasks-templates-list.component';
import { uuidGuard } from './url-guard';


export const routes: Routes = [
    { path: 'systems', component: SystemsListComponent },
    { path: 'systems/:id', canActivate: [uuidGuard], component: AboutSystemComponent },
    { path: 'tasks', component: TasksTemplatesListComponent },
    { path: '**', redirectTo: '' },
];
