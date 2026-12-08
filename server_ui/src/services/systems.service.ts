import { Injectable, inject } from '@angular/core';
import { HttpService } from './http.service';
import { WebSystem, WebSystemNew } from '../types/web-system.type';
import { UUID } from '../types/uuid.type';
import { BaseApiService } from './base-api.service';


@Injectable({
    providedIn: 'root'
})
export class WebSystemsService extends BaseApiService<WebSystem> {

    protected override endpoint: string = 'systems';
    // protected systemsList: WebSystem[] = []

    // public async loadWebSystems() {
    //     const response = await this.httpService.get<{ systems: WebSystem[]}>('systems/');
    //     if (response.status === 200) {
    //         this.systemsList = response.data.systems;
    //         return this.systemsList;
    //     }
    //     return;
    // }

    // public getSystemsList() {
    //     return this.systemsList;
    // }

    // public async addSystem(data: WebSystemNew) {
    //     return await this.httpService.post<any>('systems/add', data);
    // }

    // public async delete(id: UUID) {
    //     return await this.httpService.delete<any>('systems/delete', { params: { id: id } });
    // }

    public async start(id: UUID) {
        return await this.httpService.post<any>(`${this.endpoint}/start`, { id: id });
        // return await this.httpService.post<any>('systems/add-test', { id: id });
    }

    public async stop(id: UUID) {
        return await this.httpService.post<any>(`${this.endpoint}/stop`, { id: id });
    }

    // TODO: add scenario route
    public async addScenario(data: any, system_id: UUID) {
        return await this.httpService.post<any>(`${this.endpoint}/${system_id}/add_scenario`, data);
    }

}
