import { Component, inject, signal, OnInit, viewChild, TemplateRef, computed } from "@angular/core";
import { SHARED_UI } from "../../app/shared-ui";
import { WebSystemsService } from "../../services/systems.service";
import { AddSystemModalComponent } from "./components/add-system-modal.component";
import { NzDividerModule } from 'ng-zorro-antd/divider';
import { NzTableModule } from 'ng-zorro-antd/table';
import { IColumn, ITool } from "../items-list/items-list.component";
import { NzModalService } from "ng-zorro-antd/modal";
import { UUID } from "../../types/uuid.type";
import { IAction } from "../app-content-layout/app-content-layout.component";


interface ISystem {
    id: number;
    name: string;
}

export interface ISystemNew {
    name: string;
    url: string;
    description: string | null;
}

@Component({
    selector: 'systems-list',
    templateUrl: './systems-list.component.html',
    styleUrl: './systems-list.component.scss',
    imports: [
        SHARED_UI,
        NzTableModule,
        AddSystemModalComponent,
        NzDividerModule,
    ],
})
export class SystemsListComponent implements OnInit {

    private readonly modalService = inject(NzModalService);
    private webSystemsService = inject(WebSystemsService);
    public isLoading = signal<boolean>(false);
    readonly isAddModalVisible = signal<boolean>(false);
    readonly isAddModalLoading = signal<boolean>(false);

    private systemStatusTpl = viewChild.required<TemplateRef<{ $implicit: ISystem }>>('systemStatusTpl')
    private systemActionsTpl = viewChild.required<TemplateRef<{ $implicit: ISystem }>>('systemActionsTpl')

    readonly systemsColumns = computed<IColumn<ISystem>[]>(() => [
        { key: "name", title: "Name" },
        { key: "url", title: "URL path" },
        { key: "is_monitoring", title: "Status", render: this.systemStatusTpl() },
        { key: "", title: "Actions", render: this.systemActionsTpl() }
    ]);
    
    readonly headerActions: IAction[] = [
        {
            id: 1,
            title: "+ Add",
            func: () => this.openAddModal()
        }
    ];

    public systems_: ISystem[] = [];

    public get systems() {
        return this.webSystemsService.items;
    }

    public async ngOnInit(): Promise<void> {
        this.loadSystemsList()
    }

    public async loadSystemsList() {
        this.isLoading.set(true);
        const systems = await this.webSystemsService.loadItems();

        // if (systems) {

        // }
        // const response = await this.systemsService.getSystemsList();
        // if (response.status === 200) {
        //     this.systems = response.data.systems;
        // }
        
        this.isLoading.set(false);
    }

    public testBtn() {
        // console.log('some click', this.isLoading)
        this.isLoading.set(!this.isLoading());
    }

    public async addSystem(systemData: ISystemNew) {
        await this.webSystemsService.addItem(systemData).then(() => {
            this.closeAddModal();
            this.loadSystemsList();
        });
    }

    public async deleteSystem(id: UUID) {
        const response = await this.webSystemsService.deleteItem(id); // "db1ef19b-bebf-4f2c-b353-a45837862dc2"
        if (response.status === 200) {
            this.loadSystemsList();
        }
    }

    public async testRequest() {
        // const response: any = await this.systemsService.delete("2da07213-4f69-4fd0-bab3-b90bfcbae489");
        // const response: any = await this.webSystemsService.testRoute();
    }

    public openAddModal() {
        this.isAddModalVisible.set(true);
    }

    public closeAddModal() {
        this.isAddModalVisible.set(false);
    }

    public showDeleteConfirmModal(id: UUID) {
        this.modalService.confirm({
            nzTitle: 'Do you really Want to delete this system?',
            nzOnOk: () =>
                this.deleteSystem(id).catch(() => console.log('Oops errors!'))
        });
    }

    public async stopSystemActivity(id: UUID) {
        await this.webSystemsService.stop(id).then(async () => await this.loadSystemsList());
    }

    public async runSystemActivity(id: UUID) {
        await this.webSystemsService.start(id).then(async () => await this.loadSystemsList());
    }

    public onItemDblClick(item: any) {
        console.log('onItemDblClick', item)
    }

}
