import { filter } from "rxjs";
import { Component, inject, input, OnInit, signal } from "@angular/core";
import { SHARED_UI } from "../../app/shared-ui";
import { WebSystemsService } from "../../services/systems.service";
import { IAction } from "../app-content-layout/app-content-layout.component";
import { ScenarioModalService } from "./components/scenario-modal.service";
import { UUID } from "../../types/uuid.type";
import { WebSystem } from "../../types/web-system.type";
import { ScenariosService } from "../../services/scenarios.service";
import { ScenarioCardComponent } from "./components/scenario-card/scenario-card.component";
import { NzFlexModule } from "ng-zorro-antd/flex";
import { NzModalService } from "ng-zorro-antd/modal";
import { Scenario } from "../../types/scenario.type";


@Component({
    selector: 'about-system',
    templateUrl: './about-system.component.html',
    styleUrl: './about-system.component.scss',
    imports: [
        SHARED_UI,
        NzFlexModule,
        ScenarioCardComponent,
    ],
})
export class AboutSystemComponent implements OnInit {
    
    public id = input.required<UUID>();
    protected isLoading = signal<boolean>(false);
    private readonly modal = inject(NzModalService);
    private systemService = inject(WebSystemsService);
    private scenarioService = inject(ScenariosService);
    private scenarioModalService = inject(ScenarioModalService);
    protected systemData: WebSystem | undefined = undefined;

    readonly headerActions: IAction[] = [
        {
            id: 1,
            title: "+ Add scenario",
            func: () => this.openScenarioModal()
        }
    ];

    public async ngOnInit(): Promise<void> {
        console.log(this.id());
        await this.loadSystemData();
    }

    public async loadSystemData() {
        this.isLoading.set(true);
        this.systemData = await this.systemService.loadItemById(this.id());
        this.isLoading.set(false);
    }

    public openScenarioModal(): void {
        this.scenarioModalService.openEditModal(undefined, { system_id: this.systemData!.id })
        .pipe(
            filter(result => !!result)
        )
        .subscribe(formData => {
            this.scenarioService.addItem(formData).then(() => {
                this.loadSystemData()
            });
        });
    }

    public onEditScenarioCardHandler(data: any): void {
        this.scenarioModalService.openEditModal(data, { system_id: data?.system_id })
        .pipe(
            filter(result => !!result)
        )
        .subscribe(formData => {
            console.log(88, formData);
            this.scenarioService.updateItem(formData).then(() => {
                this.loadSystemData()
            });
        });
    }

    public onDeleteScenarioHandler(scenario: Scenario): void {
        if (scenario.is_active) {
            this.modal.info({
                nzTitle: "Scenario is running. If you want to delete this scenario, firstly stop it and try again."
            })
        } else {
            this.modal.confirm({
                nzTitle: "Are your really want to delete this scenario?",
                nzOnOk: () => {
                    this.scenarioService.deleteItem(scenario.id).then(async () => await this.loadSystemData())
                },
                nzOnCancel: () => {}
            })
        }
    }

    public onStartScenarioHandler(scenario: Scenario): void {
        if (scenario.is_active) {
            this.scenarioService.stop(scenario.id).then(async () => await this.loadSystemData());
        } else {
            this.scenarioService.start(scenario.id).then(async () => await this.loadSystemData());
        }
    }

}