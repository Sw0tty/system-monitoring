import { Injectable, inject } from '@angular/core';
import { HttpService } from './http.service';
import { WebSystem, WebSystemNew } from '../types/web-system.type';
import { UUID } from '../types/uuid.type';
import { BaseApiService } from './base-api.service';


@Injectable({
    providedIn: 'root'
})
export class TasksService extends BaseApiService<any> {

    public override endpoint: string = 'tasks_templates';
    
    public async testRoute() {
        return await this.httpService.delete<any>('systems/test');
    }

    public async getCommands() {
        return await this.httpService.get<any>(`${this.endpoint}/commands`);
    }

}
